#!/bin/bash

BASE_BRANCH=main
COUNT=2

for i in $(seq 1 $COUNT); do
  BRANCH="task/branch-$i"

  git checkout $BASE_BRANCH
  git pull

  git checkout -b $BRANCH

  # 🔧 Make your modification (example)
  echo "dump branch $i" >> dump.txt

  git add .
  git commit -m "Update prompt for task $i"

  git push -u origin $BRANCH

  # Clean up (optional)
  # git checkout $BASE_BRANCH
  # git branch -D $BRANCH
done