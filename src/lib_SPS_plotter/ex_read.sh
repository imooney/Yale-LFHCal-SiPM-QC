#!/bin/bash

num_peaks=4

bash compile.sh

#./ReadSPSData [filename] [integration begin] [integration end] [directory]

./ReadSPSData "data/SPS_250911-1506_SPS_0_0_39_4_0_0.root" 24 33 ${num_peaks} #&

#./ReadSPSData "data/SPS_250911-1506-42_0_0.root" 24 33 ${num_peaks} #&
#./ReadSPSData "data/SPS_250911-1606_13_17.root" 24 33 ${num_peaks} #&

#./ProcessSPSData [filename] [directory] 
./ProcessSPSData "converted/conv_SPS_250911-1506_SPS_0_0_39_4_0_0@24_33.root" ${num_peaks} 4 400 #&
#./ProcessSPSData "converted/conv_SPS_250911-1506-42_0_0@24_33.root" ${num_peaks} 4 400 #&
#./ProcessSPSData "converted/conv_SPS_250911-1606_13_17@24_33.root" ${num_peaks} 4 400 #&
