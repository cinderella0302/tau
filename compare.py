from pathlib import Path
import json

a = "Grit-Agent34_claude"
b = "Grit-Agent33"
print(f"Similarity Checker: {a} vs {b}")
print("===================================================")  
results_a = {}
matched_lines_a = {}    
results_b = {}
matched_lines_b= {}
win_a = 0
lose_a = 0
tie = 0

start_task = 1
end_task = 34

for i in range(start_task, end_task):
    matched_lines_a["task"+str(i)]=0
    matched_lines_b["task"+str(i)]=0
    results_a["task"+str(i)]=""
    results_b["task"+str(i)]=""

for i in range(start_task, end_task):
    print(f"Task {i}")
    folder = Path(f"./workspace/tasks/task{i}/")

    for file in folder.rglob("compare.json"):
        jsonfile = json.load(file.open())
        if jsonfile["comparison_name"] == f"{a}--vs--cursor1":
            matched_lines_a["task"+str(i)]=(jsonfile["result"]["matched_changed_lines"])
            results_a["task"+str(i)]=(str(jsonfile["result"]["total_changed_lines_a"]) + "/" + str(jsonfile["result"]["total_changed_lines_b"]) + "; M : " + str(jsonfile["result"]["matched_changed_lines"]))
        if jsonfile["comparison_name"] == f"{b}--vs--cursor1":
            matched_lines_b["task"+str(i)]=(jsonfile["result"]["matched_changed_lines"])
            results_b["task"+str(i)]=(str(jsonfile["result"]["total_changed_lines_a"]) + "/" + str(jsonfile["result"]["total_changed_lines_b"]) + "; M : " + str(jsonfile["result"]["matched_changed_lines"]))

str_result = ""
for i in matched_lines_a.keys():
    if matched_lines_a[i] > matched_lines_b[i]:
        win_a += 1
        print(f"Task {i} won by {matched_lines_a[i]} vs {matched_lines_b[i]} lines")
        str_result += f"Task {i} won : {results_a[i]} vs {results_b[i]}\n"
    elif matched_lines_a[i] < matched_lines_b[i]:
        lose_a += 1
        print(f"Task {i} lost by {matched_lines_a[i]} vs {matched_lines_b[i]} lines")
        str_result += f"Task {i} lost : {results_a[i]} vs {results_b[i]}\n"
    else:
        tie += 1
        print(f"Task {i} tied by {matched_lines_a[i]} vs {matched_lines_b[i]} lines")
        str_result += f"Task {i} tied : {results_a[i]} vs {results_b[i]}\n"

str_result = f"{a} won {win_a} times, lost {lose_a} times, tied {tie} times\n{str_result}"
open(f"similarity_checker_{a}--vs--{b}.txt", "w").write(str_result)