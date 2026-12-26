"""The standard layout of the files in data/: one line per entry."""
import json
def dump(o,ind=0):
    pad='  '*ind; one=json.dumps(o,ensure_ascii=False)
    if isinstance(o,dict) and (ind==0 or (len(one)>150 and any(isinstance(v,(dict,list)) for v in o.values()))):
        return '{\n'+',\n'.join(f'{pad}  {json.dumps(k)}: {dump(v,ind+1)}' for k,v in o.items())+f'\n{pad}}}'
    if isinstance(o,list) and o and isinstance(o[0],dict): return '[\n'+',\n'.join(f'{pad}  {json.dumps(x,ensure_ascii=False)}' for x in o)+f'\n{pad}]'
    return one
