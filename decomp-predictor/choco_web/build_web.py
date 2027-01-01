# Builds choco_web/chocobo.html (one self-contained file). Run choco_sim/build.py first.
import base64,glob,os,re,subprocess
gen=open('choco_sim/race_gen.c').read()
gen=gen[:gen.index('/* Prize tables are {count')]            # drop the command-line main
gen=re.sub(r'#include <(stdio|stdlib|string)\.h>\n','',gen)
gen=gen.replace('memset(','__builtin_memset(').replace('memcpy(','__builtin_memcpy(').replace('__builtin___builtin_','__builtin_')
open('choco_web/web_gen.c','w').write(gen+open('choco_web/api.c').read())
clang='/opt/homebrew/opt/llvm/bin/clang'
ld=glob.glob(os.path.expanduser('~/.rustup/toolchains/*/lib/rustlib/*/bin/rust-lld'))[0]
subprocess.run([clang,'--target=wasm32','-O3','-nostdlib','-fwrapv','-fno-strict-aliasing','-mbulk-memory','-w',
  '-c','choco_web/web_gen.c','-o','choco_web/race.o'],check=True)
subprocess.run([ld,'-flavor','wasm','--no-entry','choco_web/race.o','-o','choco_web/race.wasm'],check=True)
data=open('ff7-decomp-psx/src/mini/chocobo/ch_data.c').read()
prizes=re.findall(r'_SF\(16, "([^"]*)"\)',data[data.index('D_800B23EC[][16]'):])[:24]
app=open('../psxcomputed/webapp/app.js').read()
names=re.search(r'const RACER_NAMES = (\[.*?\]);',app).group(1)
html=open('choco_web/template.html').read()
html=html.replace('__NAMES__',names).replace('__PRIZES__',str(prizes)).replace('__WASM__',base64.b64encode(open('choco_web/race.wasm','rb').read()).decode())
open('choco_web/chocobo.html','w').write(html)
print(len(prizes),'prizes;',len(html),'bytes -> choco_web/chocobo.html')
