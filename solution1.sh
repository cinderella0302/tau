for i in {17..33}; do
  tau solve --task task$i --solution Grit-Agent34_claude --agent ./Grit-Agent34
  tau compare --task task$i --solutions Grit-Agent34_claude cursor1
done