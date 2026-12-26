"""Offline local llama.cpp adapter for pre-frozen Beyond71 dialogue-model-v1."""
import argparse, json, urllib.request, urllib.error, time, subprocess, pathlib, signal
from project71.dialogue_model_eval import read_jsonl, validate_public_jobs, pack_import, write_jsonl
from pathlib import Path

def main():
 p=argparse.ArgumentParser()
 p.add_argument('--run',type=Path,required=True)
 p.add_argument('--checkpoint',required=True)
 p.add_argument('--port',type=int,default=18171)
 p.add_argument('--server',default='llama-server')
 a=p.parse_args()
 jobs=read_jsonl(a.run/'jobs.jsonl');validate_public_jobs(jobs)
 if (a.run/'raw-http.jsonl').exists() or (a.run/'responses.jsonl').exists():
  raise SystemExit('Existing output; no retry/overwrite.')
 # Only an offline local-model server bound to loopback, no cloud requests.
 argv=[a.server,'-m',a.checkpoint,'--offline','--host','127.0.0.1','--port',str(a.port),'--parallel','1','--ctx-size','2048','--no-cache-prompt','--cache-ram','0','--gpu-layers','99','--alias',jobs[0]['model'],'--no-warmup']
 opener=urllib.request.build_opener(urllib.request.ProxyHandler({}))
 base=f'http://127.0.0.1:{a.port}'
 with (a.run/'server.log').open('w') as log:
  proc=subprocess.Popen(argv,stdout=log,stderr=subprocess.STDOUT)
  try:
   for i in range(120):
    if proc.poll() is not None: raise RuntimeError(f'local server exited {proc.returncode}')
    try:
     with opener.open(base+'/health',timeout=2) as r:
      if r.status==200:break
    except Exception: time.sleep(1)
   else: raise RuntimeError('local server health timeout')
   captured=[]
   with (a.run/'raw-http.jsonl').open('w') as out:
    for i,j in enumerate(jobs,1):
     rq={'model':j['model'],'messages':j['messages'],'temperature':j['parameters']['temperature'],'seed':j['parameters']['seed'],'max_tokens':j['parameters']['max_output_tokens'],'stream':False,'cache_prompt':False,'response_format':json.loads((a.run.parent/'frozen-schema-protocol.json').read_text())['response_format']}
     t=time.perf_counter(); raw=None; err=None; status=None
     try:
      req=urllib.request.Request(base+'/v1/chat/completions',data=json.dumps(rq).encode(),headers={'Content-Type':'application/json'},method='POST')
      with opener.open(req,timeout=120) as r:status=r.status;raw=r.read().decode()
      body=json.loads(raw); usage=body.get('usage',{})
      response=body['choices'][0]['message']['content']
      assert isinstance(response,str)
      rec={'job_id':j['job_id'],'status':'ok','response_text':response,'input_tokens':usage.get('prompt_tokens'),'output_tokens':usage.get('completion_tokens'),'total_tokens':usage.get('total_tokens'),'cost_usd':None,'seed_applied':True,'temperature_applied':True,'max_output_tokens_applied':True}
     except Exception as exc:
      if isinstance(exc,urllib.error.HTTPError):
       status=exc.code;raw=exc.read().decode(errors='replace')
      err=type(exc).__name__+': '+str(exc);rec={'job_id':j['job_id'],'status':'error','error':err,'response_text':None}
     rec['elapsed_ms']=round((time.perf_counter()-t)*1000,3);captured.append(rec)
     out.write(json.dumps({'job_id':j['job_id'],'request':rq,'http_status':status,'http_raw_body':raw,'error':err,'elapsed_ms':rec['elapsed_ms']},ensure_ascii=False)+'\n');out.flush()
     with (a.run/'captured.jsonl').open('a') as cf:cf.write(json.dumps(rec,ensure_ascii=False)+'\n')
     print(j['model'],i,'/',len(jobs),rec['status'],rec['elapsed_ms'],flush=True)
   records=pack_import(jobs,captured,'actual','offline llama.cpp 9870 local /v1/chat/completions, response_format json_schema constrained; exact checkpoint SHA256 pinned in plan')
   write_jsonl(a.run/'responses.jsonl',records)
  finally:
   proc.terminate()
   try:proc.wait(timeout=10)
   except subprocess.TimeoutExpired:proc.kill();proc.wait()
if __name__=='__main__':main()
