from pathlib import Path
import json
folder = Path("./workspace")
wincount = 0
losecount = 0
tiecount = 0
winners = []
for file in folder.rglob("eval.json"):
    jsonfile = json.load(file.open())
    if jsonfile["eval_name"] == "grit_v1_3--viper_v1_3":
        wincount += 1 if jsonfile["comparisons"][0]["upstream_winner"] == "grit_v1_3" else 0
        losecount += 1 if jsonfile["comparisons"][0]["upstream_winner"] == "viper_v1_3" else 0
        tiecount += 1 if jsonfile["comparisons"][0]["upstream_winner"] == "tie" else 0
        winners.append(jsonfile["task_name"] + ": " + jsonfile["comparisons"][0]["upstream_winner"])
print(wincount)
print(losecount)
print(tiecount)
open("winners.txt", "w").write("WIN: " + str(wincount))
open("winners.txt", "a").write("    LOSE: " + str(losecount))
open("winners.txt", "a").write("    TIE: " + str(tiecount))
open("winners.txt", "a").write("\n" + "\n".join(winners))