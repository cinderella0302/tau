from pathlib import Path
import json
folder = Path("./workspace")
results = []

a = "g4"
b = "cursor1"
for file in folder.rglob("compare.json"):
    jsonfile = json.load(file.open())
    if jsonfile["comparison_name"] == f"{a}--vs--{b}":
        results.append(str(jsonfile["task_name"]) + '> Changed Lines : ' + str(jsonfile["result"]["total_changed_lines_a"]) + " vs " + str(jsonfile["result"]["total_changed_lines_b"]) + "; Matched lines: " + str(jsonfile["result"]["matched_changed_lines"]) + "; Similarity Ratio: " + str(jsonfile["result"]["similarity_ratio"]))

print(f"Similarity Checker: {a} vs {b}")
print("===================================================")   
for result in results:
    print(result)

open(f"similarity_checker_{a}--vs--{b}.txt", "w").write(f"Similarity Checker: {a} vs {b}\n")
open(f"similarity_checker_{a}--vs--{b}.txt", "a").write("===================================================\n")
open(f"similarity_checker_{a}--vs--{b}.txt", "a").write("\n".join(results))