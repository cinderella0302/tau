# seq 1 20 | xargs -I{} -P 3 bash -c '
#   echo "===== task{} (grit) ====="
# #   tau solve --task task{} --solution viper_v1_3 --agent ./viper-agent
#   tau solve --task task{} --solution cursor --agent cursor
# #   echo "===== task{} (ac2i) ====="
# #   tau solve --task task{} --solution ac2i_v1_3 --agent ./tau-ac2i_v1
# '

for i in {1..20}; do
  tau solve --task task$i --solution g4 --agent ./Grit-Agent4
done