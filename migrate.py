"""Strict subset Python-to-Blood port generator. Never imports or executes source."""
import argparse, ast, hashlib, itertools, json, random, re, shutil, subprocess, tempfile
from pathlib import Path
from scan import scan

LOW,HIGH=-32768,32767
I64_LOW,I64_HIGH=-(2**63),2**63-1
IDENT=re.compile(r"^[a-z][a-z0-9_]{0,40}$")
KEYWORDS={"if","else","for","while","loop","match","return","pub","priv","let","fn","type","test","namespace","needs","fails","provide","assert","true","false","move","mut","struct","enum","service","impl","in","is","continue","break","try","catch","fail","defer","self","std"}

class Unsupported(ValueError): pass

def identifier(name):
    if not IDENT.fullmatch(name) or name in KEYWORDS: raise Unsupported("unsupported identifier")
    return name

def bounded(lo,hi):
    if lo<I64_LOW or hi>I64_HIGH: raise Unsupported("possible i64 intermediate overflow")
    return lo,hi

def expression(node,names):
    if isinstance(node,ast.Name) and node.id in names:
        return node.id,(LOW,HIGH),lambda v:v[node.id]
    if isinstance(node,ast.Constant) and type(node.value) is int and I64_LOW<node.value<=I64_HIGH:
        value=node.value
        return str(value),(value,value),lambda v:value
    if isinstance(node,ast.UnaryOp) and isinstance(node.op,ast.USub):
        s,(lo,hi),f=expression(node.operand,names)
        return f"(-({s}))",bounded(-hi,-lo),lambda v:-f(v)
    if isinstance(node,ast.BinOp) and isinstance(node.op,(ast.Add,ast.Sub,ast.Mult)):
        a,(al,ah),f=expression(node.left,names);b,(bl,bh),g=expression(node.right,names)
        if isinstance(node.op,ast.Add): op="+",bounded(al+bl,ah+bh),lambda v:f(v)+g(v)
        elif isinstance(node.op,ast.Sub): op="-",bounded(al-bh,ah-bl),lambda v:f(v)-g(v)
        else:
            ends=[x*y for x in (al,ah) for y in (bl,bh)]
            op="*",bounded(min(ends),max(ends)),lambda v:f(v)*g(v)
        symbol,interval,compute=op
        return f"({a} {symbol} {b})",interval,compute
    raise Unsupported(f"unsupported expression: {type(node).__name__}")

def translate(node):
    if not isinstance(node,ast.FunctionDef) or node.decorator_list or not isinstance(node.returns,ast.Name) or node.returns.id!="int":
        raise Unsupported("requires undecorated def with -> int")
    args=node.args
    if args.posonlyargs or args.kwonlyargs or args.vararg or args.kwarg or args.defaults or not 1<=len(args.args)<=4:
        raise Unsupported("requires one to four plain positional arguments")
    name=identifier(node.name)
    names=[]
    for arg in args.args:
        if not isinstance(arg.annotation,ast.Name) or arg.annotation.id!="int": raise Unsupported("all arguments must be annotated int")
        names.append(identifier(arg.arg))
    body=node.body
    if body and isinstance(body[0],ast.Expr) and isinstance(body[0].value,ast.Constant) and isinstance(body[0].value.value,str): body=body[1:]
    if len(body)!=1 or not isinstance(body[0],ast.Return): raise Unsupported("requires one return expression")
    code,bounds,compute=expression(body[0].value,set(names))
    params=", ".join(x+": i64" for x in names)
    lines=[f"pub fn {name}({params}) -> i64 {{",f"    {code}","}","",f'test "parity {name}" {{']
    rng=random.Random(2026)
    candidates=list(itertools.product((LOW,0,HIGH),repeat=len(names)))+[
        tuple(rng.randint(LOW,HIGH) for _ in names) for _ in range(16)]
    for vals in candidates:
        expected=compute(dict(zip(names,vals)))
        lines.append(f"    assert {name}({', '.join(map(str,vals))}) == {expected}")
    lines.append("}")
    return "\n".join(lines),{"function":name,"vectors":len(candidates),"range":[LOW,HIGH],"result_bounds":bounds}

def convert(root,out,compiler):
    root=Path(root).resolve(strict=True);out=Path(out).resolve()
    if out.exists() or out==root or root in out.parents: raise ValueError("output must be new and outside the source workspace")
    out.parent.mkdir(parents=True,exist_ok=True)
    report={"schema":1,"input_contract":"signed 16-bit integers; exact checked i64 intermediate arithmetic","converted":[],"skipped":[]}
    with tempfile.TemporaryDirectory(prefix="blood-port-",dir=out.parent) as d:
        stage=Path(d)/"result";stage.mkdir()
        for item in scan(root)["files"]:
            if item["language"]!="Python":
                report["skipped"].append({"file":item["path"],"reason":"inventory only; no translator for this language"});continue
            p=root/item["path"]
            if p.is_symlink() or not p.is_file() or p.stat().st_size>256000:
                report["skipped"].append({"file":item["path"],"reason":"path changed or file too large"});continue
            try: tree=ast.parse(p.read_text(encoding="utf-8"))
            except (SyntaxError,UnicodeError,OSError):
                report["skipped"].append({"file":item["path"],"reason":"cannot parse"});continue
            # Imports, module runtime and external names are not translated.
            for node in tree.body:
                if not isinstance(node,(ast.FunctionDef,ast.AsyncFunctionDef)): continue
                try: source, evidence=translate(node)
                except Unsupported as ex: report["skipped"].append({"file":item["path"],"function":node.name,"reason":str(ex)});continue
                key=hashlib.sha256((item["path"]+":"+node.name+":"+str(node.lineno)).encode()).hexdigest()[:12]
                ns="port_"+key; dest=stage/ns;dest.mkdir()
                (dest/"package.blood").write_text('Package {\n    name: "'+ns+'"\n    version: "0.1.0"\n}\n')
                (dest/"lib.blood").write_text("namespace "+ns+"\n\n"+source+"\n")
                for cmd in (["check","--frozen"],["test","--frozen"],["lint","--frozen"]):
                    r=subprocess.run([compiler,*cmd],cwd=dest,capture_output=True,text=True,timeout=60)
                    if r.returncode: raise RuntimeError(f"{ns} {cmd[0]} failed: {r.stdout[-2000:]} {r.stderr[-2000:]}")
                report["converted"].append({"file":item["path"],"package":ns,**evidence})
        (stage/"migration-report.json").write_text(json.dumps(report,indent=2)+"\n")
        stage.rename(out)
    return report

def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument("source");p.add_argument("output");p.add_argument("--compiler",default="blood")
    a=p.parse_args();print(json.dumps(convert(a.source,a.output,a.compiler),indent=2))
if __name__=="__main__": main()
