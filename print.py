import json
task = 'task4'
agent = 'Grit-Agent34'
path = f'/root/workspace/work/tau/workspace/tasks/{task}/solutions/{agent}/solve.json'
d = json.load(open(path))
r = d.get('result', {})
result = 'RAW OUTPUT:\n'
result += r.get('raw_output','')
result += '\n---EXIT---' + str(r.get('exit_reason')) + '\n'
result += '---SUCCESS---' + str(r.get('success')) + '\n'
result += '---ELAPSED---' + str(r.get('elapsed_seconds')) + '\n'
open(f'solve_{agent}_{task}.txt', 'w').write(result)
