#!/bin/bash
# Run with
#        ./SPSmeas .
# to run with current directory as base argument

left=(24)
right1=(33)

mkdir converted
rm converted/*
wait

for filename in data/SPS*.root; do
  echo $filename
  for l in "${left[@]}"
  do
    for r in "${right1[@]}"
    do
      #./ReadSPSData [filename] [integration begin] [integration end] [directory]
      echo "l ${l}, r ${r}"
      ./ReadSPSData  "$filename" ${l} ${r} $1 #&
    done
  done
  wait
done




wait

nofpeak=(4 )
#fitwidth=(200 250 300 350 400 450 500 550 600 650 700 750 800)
fitwidth=(400 )

for filename in converted/conv_SPS_*.root; do
  echo $filename
  for n in "${nofpeak[@]}"
  do
    for f in "${fitwidth[@]}"
    do
      ./ProcessSPSData "$filename" $1 ${n} ${f} #&
    done
  done
  wait
done

# ./SPSmeas.sh 001
