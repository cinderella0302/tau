for i in {23..33}; do
  tau solve --task task$i --solution Grit-Agent34 --agent ./Grit-Agent34
  tau compare --task task$i --solutions Grit-Agent34 cursor1
done