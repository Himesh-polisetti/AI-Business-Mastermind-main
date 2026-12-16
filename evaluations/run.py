"""Offline routing benchmark; optional explicit opt-in LangSmith dataset evaluation."""
import argparse
import asyncio
import json
from pathlib import Path
from backend.app.agents.planning import classify_rules

def rows(): return [json.loads(line) for line in Path('evaluations/dataset.jsonl').read_text().splitlines() if line.strip()]
def offline():
    cases=rows(); results=[{'question':r['question'],'expected':r['intent'],'actual':classify_rules(r['question'])} for r in cases]
    print(json.dumps({'accuracy':sum(r['expected']==r['actual'] for r in results)/len(results),'results':results},indent=2))
def online():
    from langsmith import Client
    from langsmith.evaluation import evaluate
    from backend.app.agents.graph import business_graph
    from backend.app.core.config import get_settings
    s=get_settings(); client=Client(api_key=s.langsmith_api_key)
    name='abm-routing-v1'
    if not client.has_dataset(dataset_name=name):
        ds=client.create_dataset(name); client.create_examples(dataset_id=ds.id,inputs=[{'question':r['question']} for r in rows()],outputs=[{'intent':r['intent']} for r in rows()])
    def target(inputs):
        result=asyncio.run(business_graph.ainvoke({'question':inputs['question'],'findings':[],'replans':0}))
        return {'intent':result.get('intent'),'answer':result.get('final_answer'),'verified':result.get('verified',False)}
    def routing(outputs,reference_outputs): return {'key':'intent_accuracy','score':int(outputs['intent']==reference_outputs['intent'])}
    evaluate(target,data=name,evaluators=[routing],experiment_prefix='abm-commit8',client=client,max_concurrency=1)
if __name__=='__main__':
    parser=argparse.ArgumentParser(); parser.add_argument('--langsmith',action='store_true'); args=parser.parse_args(); online() if args.langsmith else offline()
