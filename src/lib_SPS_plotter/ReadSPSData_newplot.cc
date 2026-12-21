#include "SPSBinaryFile.h"
#include "TGraph.h"
#include "TCanvas.h"
#include "TAxis.h"
#include "TH1.h"
#include "TFile.h"
#include "TNtupleD.h"
#include "TTree.h"
#include "TFile.h"
#include "TROOT.h"
#include "TBrowser.h"
#include <TObject.h>
#include <limits.h>
#include <stdint.h>
#include<unistd.h>

void calculate_integrals(TTree *tree, int32_t int_start, int32_t int_end, int32_t *integral_buffer)
{
	int32_t events = tree->GetEntries();
	
	uint16_t waveform[128];
	tree->SetBranchAddress("waveform", waveform);
	for(int32_t event=0; event < events; event++)
	{
		int32_t integral = 0;
		
		tree->GetEntry(event);
		for(int32_t i=int_start;i<int_end;i++)
		{
			integral += waveform[i];
		}
		integral_buffer[event] = integral;
	}
}

void calculate_integrals(TTree *tree, int32_t int_start, int32_t int_end, int32_t *integral_buffer , int32_t *int_min, int32_t *int_max)
{
	int32_t events = tree->GetEntries();
	
	uint16_t waveform[128];
	tree->SetBranchAddress("waveform", &waveform);
	
	*int_min = INT_MAX;
	*int_max = INT_MIN;

	for(int32_t event=0; event < events; event++)
	{
		int32_t integral = 0;
		
		tree->GetEntry(event);
		for(int32_t i=int_start;i<int_end;i++)
		{
			integral += waveform[i];
		}
		integral_buffer[event] = integral;
		
		//printf("integral:%d\n", integral);
		if(integral < *int_min)
			*int_min = integral;
		if(integral > *int_max)
			*int_max = integral;
	}
}



int main(int argc, char** argv)
{
	int32_t integral_start = atoi(argv[2]);
	int32_t integral_end = atoi(argv[3]);
  //SPSBinaryFile file(argv[1], atoi(argv[2]), atoi(argv[3]));
  //file.Print();
  
    std::string filename(argv[1]);
	uint8_t fname_start = filename.find_last_of("/") +1 ;
	filename = filename.substr(fname_start);
  
	TFile *f = new TFile(argv[1]);
	f->GetListOfKeys()->Sort();
	//f->GetListOfKeys()->Print();
	int32_t numofmeas = f->GetListOfKeys()->GetSize() -1;
	
	std::cout<<"Number of measurement point: "<<numofmeas<<std::endl;
	if (numofmeas>11){
		std::cout<<"ERROR: Too many measurement point!"<<std::endl;
		exit(1);
	}
	
	TTree *metadata_tree = NULL;
	metadata_tree = (TTree*)f->Get("step_metadata");
	if(metadata_tree == NULL)
	{
		printf("ERROR:no metadata_tree in the file!!!\n");
		exit(1);
	}
	float voltage;
	float temps_before[10], temps_after[10];
	uint32_t casette_pos;
	metadata_tree->SetBranchAddress("voltage", &voltage);
	metadata_tree->SetBranchAddress("casette_pos", &casette_pos);
	metadata_tree->SetBranchAddress("temp_before", temps_before);
	metadata_tree->SetBranchAddress("temp_after", temps_after);
  
    std::string SIPM_ID = filename.substr(filename.find_first_of("_") + 1);
	SIPM_ID = SIPM_ID.substr(0, SIPM_ID.find_first_of("."));
 	
	char buffer[200];
	// printf("%s\n", filename.c_str());
	//sscanf(filename.c_str(),"SIPM%u.",&SIPM_ID);
	snprintf(buffer,80,"converted/conv_SPS_%s@%d_%d.root", SIPM_ID.c_str(), atoi(argv[2]), atoi(argv[3]));
	std::cout<<"SPS file "<<buffer<<std::endl;
	TFile *outfile = new TFile(buffer,"RECREATE");  
	
	
	for(int32_t i=0;i<numofmeas;i++)
	{
		 std::string ttree_name("step:");
		 ttree_name += std::to_string(i);
		// std::cout<<ttree_name<<std::endl;
		 TTree *tree = (TTree*)f->Get(ttree_name.c_str());
		 if(tree == NULL)
		 {
			std::cout<<"ERROR: no "<< ttree_name << "tree in a file"<<std::endl;
			exit(1);
		 }
		 int32_t events = tree->GetEntries();
		 std::cout<<"tree:" << ttree_name << " Number of events:"<<events<<std::endl;
		 
		 int32_t *integral_buffer = new int32_t[events];
		 int32_t histo_min, histo_max;
		 //tree->Show(0);
		 calculate_integrals(tree, integral_start, integral_end, integral_buffer, &histo_min, &histo_max);
		 std::cout<<"histo_min:"<< histo_min  <<" histo_max:"<< histo_max << std::endl;
		 
		 int32_t range = histo_max - histo_min;
		 metadata_tree->GetEntry(i);
		 
		 //float avg_temps[10];
		 float avg_temp;
		 /*
		 for(int i=0;i<10;i++)
		 {
			avg_temps[i] = (temps_before[i]+temps_after[i])/2;
			//printf("%.2f\n", avg_temps[i]);
		 }
		 */
		// const uint8_t temp_sensor_lut[32] = {0,0,4,4,0,0,4,4,1,1,5,5,1,1,5,5,2,2,6,6,2,2,6,6,3,3,7,7,3,3,7,7};
		  
		avg_temp = (temps_before[4] + temps_after[4] + temps_before[5] + temps_after[5]) / 4.0; //use plate left, right after, before avg
		// avg_temp = avg_temps[temp_sensor_lut[casette_pos]];
		// std::cout<<"casette_pos:" << casette_pos<<std::endl;;
		 
		 
		 char buffer[200];
		 snprintf(buffer,20,"SPS_%d_%d", (int)(voltage*1000), (int)(avg_temp*1000));
		 TH1* sps = new TH1D(buffer, buffer, 550, int(histo_min - range*0.05), int(histo_max + range*0.05));
    TH2D* waveform_overlay = new TH2D(Form("%s_2D",buffer), Form("%s_2D",buffer),
                                      128, 0, 128,
                                      200, 0, 2000);
    
    
		 //fill SPS histogram
    uint16_t waveform[128];
    tree->SetBranchAddress("waveform", &waveform);
		 for(uint32_t event=0;event<events;event++)
		 {
			sps->Fill(integral_buffer[event]);
       
       tree->GetEntry(event);
       for(int32_t i=integral_start; i<integral_end; i++)
       {
         waveform_overlay->Fill(i, waveform[i]);
       }
       
       
		 }
		 
		
		 outfile->cd();
		 sps->Write();
		 
		 delete sps;
		 
		 delete[] integral_buffer;
    
    
    
    TCanvas* c = new TCanvas();
    waveform_overlay->Draw();
    c->SaveAs(Form("plots/hist_waveform_overlay_%d_%d.pdf",
                   (int)(voltage*1000),
                   (int)(avg_temp*1000)));
    delete c;
	}
	
	outfile->Close();
	delete outfile;
	
	/*
  //get range of histogram + instantiation
  int32_t histomin = file.GetPulseIntegrals()[0];
  int32_t histomax = file.GetPulseIntegrals()[0];
  for(uint32_t i=0;i<file.NPulses();i++){
    if (file.GetPulseIntegrals()[i] > histomax)
    histomax = file.GetPulseIntegrals()[i];
    if (file.GetPulseIntegrals()[i] < histomin)
    histomin = file.GetPulseIntegrals()[i];
  }
  int32_t range = histomax - histomin;
  char buffer[200];
  sprintf(buffer, "SPS_%d_%d", (int)(file.GetVoltage()*1000), (int)(file.SPSTemperature()*1000));
  TH1* sps = new TH1D(buffer, buffer, 550, int(histomin - range*0.05), int(histomax + range*0.05));


  //fill and draw SPS histogram
  for(uint32_t i=0;i<file.NPulses();i++){
    sps->Fill(file.GetPulseIntegrals()[i]);
  }

  sprintf(buffer, "../test1/%s/SPS/SPS_%d_%d_%d.root", argv[4], file.GetSiPMID(),atoi(argv[2]), atoi(argv[3]));
  // sprintf(buffer, "SPS/SPS_%d.root", file.GetSiPMID());
  std::cout<<"SPS file "<<buffer<<std::endl;
  TFile *outfile = new TFile(buffer,"UPDATE");
  sps->Write();
  outfile->Close();




  //Get first window from data file
  sprintf(buffer, "FirstWindow_%d", (int)(file.GetVoltage()*1000));
  TH1* firstWindow = new TH1D(buffer, buffer, file.GetWindowSize(), 0, file.GetWindowSize()-1);
  sprintf(buffer, "MiddleWindow_%d", (int)(file.GetVoltage()*1000));
  TH1* middleWindow = new TH1D(buffer, buffer, file.GetWindowSize(), 0, file.GetWindowSize()-1);
  sprintf(buffer, "LastWindow_%d", (int)(file.GetVoltage()*1000));
  TH1* lastWindow = new TH1D(buffer, buffer, file.GetWindowSize(), 0, file.GetWindowSize()-1);
  for(uint32_t i=0;i<file.GetWindowSize();i++){
    firstWindow->SetBinContent(i+1, file.GetFirstWindow()[i]);
    middleWindow->SetBinContent(i+1, file.GetMiddleWindow()[i]);
    lastWindow->SetBinContent(i+1, file.GetLastWindow()[i]);
  }

  sprintf(buffer, "../test1/%s/SPS/FullWindow_%d_%d_%d.root", argv[4], file.GetSiPMID(),atoi(argv[2]), atoi(argv[3]));
  //  sprintf(buffer, "SPS/FullWindow_%d.root", file.GetSiPMID());
  std::cout<<"Full file "<<buffer<<std::endl;
  TFile *outfile2 = new TFile(buffer,"UPDATE");
  firstWindow->Write();
  middleWindow->Write();
  lastWindow->Write();
  outfile2->Close();

*/
  return 0;
}
