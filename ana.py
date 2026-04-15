from pathlib import Path
import json
folder = Path("./workspace")
wincount = 0
losecount = 0
tiecount = 0
winners = []
for file in folder.rglob("compare.json"):
    jsonfile = json.load(file.open())
    if jsonfile["comparison_name"] == "grit_v1_3--vs--viper_v1_3":
        wincount += 1 if jsonfile["result"]["total_changed_lines_a"] > jsonfile["result"]["total_changed_lines_b"] else 0
        losecount += 1 if jsonfile["result"]["total_changed_lines_b"] > jsonfile["result"]["total_changed_lines_a"] else 0
        tiecount += 1 if jsonfile["result"]["total_changed_lines_a"] == jsonfile["result"]["total_changed_lines_b"] else 0
        winners.append(str(jsonfile["task_name"]) + ' : ' + str(jsonfile["result"]["total_changed_lines_a"]) + " vs " + str(jsonfile["result"]["total_changed_lines_b"]))
print(wincount)
print(losecount)
print(tiecount)
open("winners.txt", "w").write("WIN: " + str(wincount))
open("winners.txt", "a").write("    LOSE: " + str(losecount))
open("winners.txt", "a").write("    TIE: " + str(tiecount))
open("winners.txt", "a").write("\n" + "\n".join(winners))

