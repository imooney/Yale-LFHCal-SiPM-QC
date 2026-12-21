#include <fstream>
#include <iostream>
#include <string>
#include "TCanvas.h"
#include "TH1.h"
#include "TF1.h"
#include "TFile.h"
#include "TGaxis.h"
#include "TLegend.h"
#include "TSpectrum.h"
#include "TKey.h"
#include "TGraphErrors.h"
#include "TMultiGraph.h"
#include "TText.h"
#include "TMath.h"
#include "TRandom3.h"
#include <sstream>
#include <stdint.h>
#include "root_draw_tools.h"
#include "stylePrakhar.h"


#define prakharMode

bool extrap_to_zero = true;

bool calcAvgChargeDiffs(const int nofpeaks, TH1* meandist, Double_t &charge, Double_t &varcharge, int usedpeaks){
	double gains[5];
	if (usedpeaks==6){
		if (nofpeaks>5)	{
			gains[0] = meandist->GetBinContent(2) - meandist->GetBinContent(1);
			gains[1] = meandist->GetBinContent(3) - meandist->GetBinContent(2);
			gains[2] = meandist->GetBinContent(4) - meandist->GetBinContent(3);
			gains[3] = meandist->GetBinContent(5) - meandist->GetBinContent(4);
			gains[4] = meandist->GetBinContent(6) - meandist->GetBinContent(5);
			charge = (gains[0] + gains[1] + gains[2] + gains[3] + gains[4])/5.0;
			varcharge = sqrt((pow(gains[0] - charge,2) + pow(gains[1] - charge,2) + pow(gains[2] - charge,2) + pow(gains[3] - charge,2) + pow(gains[4] - charge,2)));
			varcharge/= sqrt(5);
			//	std::cout<<"ABCDEF "<<gains[0]<<" "<<gains[1]<<" "<<gains[2]<<" "<<gains[3]<<" "<<charge<<" "<<varcharge<<std::endl;
		}
		else if (nofpeaks==5)	{
			gains[0] = meandist->GetBinContent(2) - meandist->GetBinContent(1);
			gains[1] = meandist->GetBinContent(3) - meandist->GetBinContent(2);
			gains[2] = meandist->GetBinContent(4) - meandist->GetBinContent(3);
			gains[3] = meandist->GetBinContent(5) - meandist->GetBinContent(4);
			charge = (gains[0] + gains[1] + gains[2] + gains[3])/4.0;
			varcharge = sqrt((pow(gains[0] - charge,2) + pow(gains[1] - charge,2) + pow(gains[2] - charge,2) + pow(gains[3] - charge,2)));
			varcharge/= sqrt(4);
			//	std::cout<<"ABCDEF "<<gains[0]<<" "<<gains[1]<<" "<<gains[2]<<" "<<gains[3]<<" "<<charge<<" "<<varcharge<<std::endl;
		}
		else if (nofpeaks==4)	{
			gains[0] = meandist->GetBinContent(2) - meandist->GetBinContent(1);
			gains[1] = meandist->GetBinContent(3) - meandist->GetBinContent(2);
			gains[2] = meandist->GetBinContent(4) - meandist->GetBinContent(3);
			charge = (gains[0] + gains[1] + gains[2])/3.0;
			varcharge = sqrt((pow(gains[0] - charge,2) + pow(gains[1] - charge,2) + pow(gains[2] - charge,2)));
			varcharge/= sqrt(3);
		}
		else if (nofpeaks==3){	//First 2 distances. Rarely used, we always want at least 3
			gains[0] = meandist->GetBinContent(2) - meandist->GetBinContent(1);
			gains[1] = meandist->GetBinContent(3) - meandist->GetBinContent(2);
      std::cout << "Gains :: " << gains[0] << ", " << gains[1] << std::endl;
			charge = (gains[0] + gains[1])/2.0;
			varcharge = sqrt(     pow(gains[0] - charge,2) + pow(gains[1] - charge,2));
			varcharge/= sqrt(2);
		}
		else{
			std::cout<<"ERROR: Less than 3 peaks found! Skipping hist. " << std::endl;
      gains[0] = 0;
      gains[1] = 0;
      gains[2] = 0;
      gains[3] = 0;
      gains[4] = 0;
      charge = 0;
      varcharge = 0;
      return 1;
		}
	}

	if (usedpeaks==5){
		if (nofpeaks>4)	{
			gains[0] = meandist->GetBinContent(2) - meandist->GetBinContent(1);
			gains[1] = meandist->GetBinContent(3) - meandist->GetBinContent(2);
			gains[2] = meandist->GetBinContent(4) - meandist->GetBinContent(3);
			gains[3] = meandist->GetBinContent(5) - meandist->GetBinContent(4);
			charge = (gains[0] + gains[1] + gains[2] + gains[3])/4.0;
			varcharge = sqrt((pow(gains[0] - charge,2) + pow(gains[1] - charge,2) + pow(gains[2] - charge,2) + pow(gains[3] - charge,2)));
			varcharge/= sqrt(4);
			//	std::cout<<"ABCDEF "<<gains[0]<<" "<<gains[1]<<" "<<gains[2]<<" "<<gains[3]<<" "<<charge<<" "<<varcharge<<std::endl;
		}
		else if (nofpeaks==4)	{
			gains[0] = meandist->GetBinContent(2) - meandist->GetBinContent(1);
			gains[1] = meandist->GetBinContent(3) - meandist->GetBinContent(2);
			gains[2] = meandist->GetBinContent(4) - meandist->GetBinContent(3);
			charge = (gains[0] + gains[1] + gains[2])/3.0;
			varcharge = sqrt((pow(gains[0] - charge,2) + pow(gains[1] - charge,2) + pow(gains[2] - charge,2)));
			varcharge/= sqrt(3);
		}
		else if (nofpeaks==3){	//First 2 distances. Rarely used, we always want at least 3
			gains[0] = meandist->GetBinContent(2) - meandist->GetBinContent(1);
			gains[1] = meandist->GetBinContent(3) - meandist->GetBinContent(2);
      std::cout << "Gains :: " << gains[0] << ", " << gains[1] << std::endl;
			charge = (gains[0] + gains[1])/2.0;
			varcharge = sqrt(     pow(gains[0] - charge,2) + pow(gains[1] - charge,2));
			varcharge/= sqrt(2);
		}
		else{
      std::cout<<"ERROR: Less than 3 peaks found! Skipping hist. " << std::endl;
      gains[0] = 0;
      gains[1] = 0;
      gains[2] = 0;
      gains[3] = 0;
      gains[4] = 0;
      charge = 0;
      varcharge = 0;
      return 1;
		}
	}

	if (usedpeaks==4){
		if (nofpeaks>3)	{
			gains[0] = meandist->GetBinContent(2) - meandist->GetBinContent(1);
			gains[1] = meandist->GetBinContent(3) - meandist->GetBinContent(2);
			gains[2] = meandist->GetBinContent(4) - meandist->GetBinContent(3);
			charge = (gains[0] + gains[1] + gains[2])/3.0;
			varcharge = sqrt((pow(gains[0] - charge,2) + pow(gains[1] - charge,2) + pow(gains[2] - charge,2)));
			varcharge/= sqrt(3);
			//	std::cout<<"ABCDEF "<<gains[0]<<" "<<gains[1]<<" "<<gains[2]<<" "<<charge<<" "<<varcharge<<std::endl;
		}
		else if (nofpeaks==3){	//First 2 distances. Rarely used, we always want at least 3
			gains[0] = meandist->GetBinContent(2) - meandist->GetBinContent(1);
			gains[1] = meandist->GetBinContent(3) - meandist->GetBinContent(2);
      std::cout << "Gains :: " << gains[0] << ", " << gains[1] << std::endl;
			charge = (gains[0] + gains[1])/2.0;
			varcharge = sqrt(     pow(gains[0] - charge,2) + pow(gains[1] - charge,2));
			varcharge/= sqrt(2);
		}
		else{
      std::cout<<"ERROR: Less than 3 peaks found! Skipping hist. " << std::endl;
      gains[0] = 0;
      gains[1] = 0;
      gains[2] = 0;
      gains[3] = 0;
      gains[4] = 0;
      charge = 0;
      varcharge = 0;
      return 1;
		}
	}


  return 0;
}// End of calcAvgChargeDiffs


int main(int argc, char** argv){
#ifdef prakharMode
  setStylePrakhar();
#endif

	int usedpeaks = atoi((argv[3]));
	double fitWidth = atoi((argv[4]))/1000.0;
	char buffer[200];
  
	const int maxpeaks = 15;
	if (argc<2){
		std::cout<<"ERROR: Filename is missing!"<<std::endl;
		exit(1);
	}
	std::string filename(argv[1]);
	uint8_t firstdelimiter = filename.rfind("SPS_");
	//uint8_t lastdelimiter = filename.find_last_of("@");
	std::string sipmid = filename.substr(firstdelimiter+4);
	sipmid = sipmid.substr(0, sipmid.find_last_of("@"));

	//char *csipmid = new char[sipmid.length() + 1];
	//strcpy(csipmid, sipmid.c_str());

	std::cout << "Sipm ID: " << sipmid << std::endl;

	TFile *f = new TFile(argv[1]);
	f->GetListOfKeys()->Sort();
	//f->GetListOfKeys()->Print();
	int numofhistos = f->GetListOfKeys()->GetSize();
	std::cout<<"Number of histograms: "<<numofhistos<<std::endl;
	if (numofhistos>11){
		std::cout<<"ERROR: Too many histograms!"<<std::endl;
		exit(1);
	}

	TH1D** histos = new TH1D*[numofhistos];
	TH1D** backgrounds = new TH1D*[numofhistos];
	TH1D** histos_without_bg = new TH1D*[numofhistos];
	double* voltages = new double[numofhistos];
	std::vector<double> temperatures(numofhistos);
	double* avgGains = new double[numofhistos];
	TSpectrum** spectrum = new TSpectrum*[numofhistos];
	double gainUncertainties[numofhistos];
	double voltageUncertainties[numofhistos];
	double avgTemperature = 0;
	TCanvas *canvas;
	TGraph *breakDownGraph;
	TGraph *breakDownGraphPre;
	TF1 *f2;
	TF1 *f2Pre;
	double p0, p1, p0err, p1err, chi2ndf, Vbd, Vbd_compensated, chi2;
	double vBDPre;
  

  bool skip[10] = {0}; // Skip histograms where less than 3 peaks are found
	for(int i=0;i<numofhistos;i++){
		std::string histoname(f->GetListOfKeys()->At(i)->GetName());
		uint8_t firstdelimiter = histoname.find_first_of("_");
		uint8_t lastdelimiter = histoname.find_last_of("_");
		uint8_t voltagelen = lastdelimiter - firstdelimiter;
		voltages[i] = atof(histoname.substr(firstdelimiter+1 , voltagelen).c_str())/1000.0;
		temperatures[i] = atof(histoname.substr(lastdelimiter+1).c_str())/1000.0;
		histos[i] = (TH1D*) ((TKey*)f->GetListOfKeys()->At(i))->ReadObj();
		voltageUncertainties[i] = 0.002;  //DMM datasheet
		avgTemperature+=temperatures[i];
		//	std::cout<<"ABCDEF "<<i<<" "<<temperatures[i]<<std::endl;
	}
	avgTemperature/=numofhistos;
  

	double Temperature_uncertainty = TMath::StdDev(temperatures.begin(), temperatures.end());
	std::cout << "Average temperature: " << avgTemperature << " +/- " << Temperature_uncertainty << std::endl;

	for(int i=0;i<numofhistos-1;i++){
		if (voltages[i] <= voltages[i+1]+0.001 && voltages[i] >= voltages[i+1]-0.001){
			std::cout<<"ERROR: multiple histograms exist for the same voltage: "<<voltages[i]<<std::endl;
			exit(1);
		}
	}
  
	for(int i=0;i<numofhistos;i++){
		spectrum[i] = new TSpectrum(maxpeaks);
		backgrounds[i] = (TH1D*)spectrum[i]->Background(histos[i],20,"BackOrder2,backsmoothing3");
		histos_without_bg[i] = (TH1D*) histos[i]->Clone();
		histos_without_bg[i]->Add(histos[i],backgrounds[i],1,-1);
		int nofpeaks = spectrum[i]->Search(histos_without_bg[i],5,"new",0.2);		//search of the SPS peaks
    std::cout << "Number of peaks used in fitting :: " << nofpeaks << std::endl;
		double* peaks = spectrum[i]->GetPositionX();			//get peak values
		std::sort(peaks,peaks+nofpeaks);					//order is important because we use the first peaks
		double* means = new double[nofpeaks];
		double* sigmas = new double[nofpeaks];
		TH1* meanhisto  = new TH1D("Mean values", "Mean values", maxpeaks, 0.5, maxpeaks+0.5);
		meanhisto->SetStats(0);

		double fitRange = ((peaks[1]-peaks[0])*fitWidth) / 2;
		for(int j=0;j<nofpeaks;j++){
			TF1 *f1 = new TF1("f1","gaus",peaks[j]-fitRange,peaks[j]+fitRange);
			f1->SetParameter(1,peaks[j]);
			histos_without_bg[i]->Fit("f1","R+Q"); //signal
			means[j] = f1->GetParameter(1);
			sigmas[j] = f1->GetParameter(2);
			meanhisto->SetBinContent(j+1, means[j]);
			delete f1;
		}

    skip[i] = calcAvgChargeDiffs(nofpeaks, meanhisto, avgGains[i], gainUncertainties[i],usedpeaks);	//get average distance of the first 4 peaks and deviation of these distances
    
		delete peaks;
		delete[] means;
		delete[] sigmas;
		delete meanhisto;
	}

	// one fit to set the bins for uncVBD
	breakDownGraphPre = new TGraphErrors(numofhistos, voltages, avgGains, voltageUncertainties, gainUncertainties);
	//
	f2Pre = new TF1("f2Pre","pol1",voltages[0],voltages[numofhistos-1]);
	breakDownGraphPre->Fit("f2Pre","R+Q");
	p0 = f2Pre->GetParameter(0);
	p1 = f2Pre->GetParameter(1);
	//std::cout<<"ABCDEF "<<p0<<" "<<p1<<std::endl;
	vBDPre = -1.0 * p0/p1;
	delete breakDownGraphPre;
	delete f2Pre;



	TH1F *uncVBD = new TH1F("uncVBD","uncVBD",300,vBDPre - 0.30, vBDPre + 0.30 );
	/* Breakdown voltage uncertainty calculation */
	TRandom3* gRandom = new TRandom3();
	double* gainsForUncertainty = new double[numofhistos];
	std::vector<double> Vbds(10000);
	std::vector<double> p0V(10000);
	std::vector<double> p1V(10000);
	for(int i=0; i<10000; i++){
		for(int j=0; j<numofhistos; j++){
			gainsForUncertainty[j] = gRandom->Gaus(avgGains[j], gainUncertainties[j]);
		}
		breakDownGraph = new TGraphErrors(numofhistos, voltages, gainsForUncertainty, voltageUncertainties, gainUncertainties);
		f2 = new TF1("f2","pol1",voltages[0],voltages[numofhistos-1]);		//linear fit
		f2->SetParameter(0,-10);
		f2->SetParameter(1,0.3);
		breakDownGraph->Fit("f2","R+Q");
		p0 = f2->GetParameter(0);
		p1 = f2->GetParameter(1);
		p0V[i] = p0; p1V[i] = p1;
		Vbds[i] = -1.0 * p0/p1;
		uncVBD->Fill(-1.0 * p0/p1);
		delete breakDownGraph;
		delete f2;
	}
	// std::cout<<"ABCDEF ";
	// for(int i=0; i<100; i++){std::cout<<Vbds[i]<<" ";}
	// std::cout<<" "<<std::endl;
	// double Vbd_uncertainty = TMath::StdDev(Vbds.begin(), Vbds.end());

	double p0mean = TMath::Mean(p0V.begin(), p0V.end());
	double p1mean = TMath::Mean(p1V.begin(), p1V.end());

	TF1 *f3 = new TF1("f3","gaus",vBDPre - 0.20, vBDPre + 0.20);
	f3->SetParameter(1,uncVBD->GetMean());
	uncVBD->Fit("f3","R+Q"); //signal
	double Vbd_mean =  f3->GetParameter(1);
	double Vbd_uncertainty = f3->GetParameter(2);

//	delete f3;

	/* End of breakdown voltage uncertainty calculation */



  // Loop over data and report on the points
	breakDownGraph = new TGraphErrors(numofhistos, voltages, avgGains, voltageUncertainties, gainUncertainties);
  std::cout << "Voltages :: {";
  for (int h = 0; h < numofhistos; ++h) {
    std::cout << voltages[h];
    if (h != numofhistos - 1) std::cout << ", ";
  }
  std::cout << "}." << std::endl;
  
  std::cout << "Voltage errors :: {";
  for (int h = 0; h < numofhistos; ++h) {
    std::cout << voltageUncertainties[h];
    if (h != numofhistos - 1) std::cout << ", ";
  }
  std::cout << "}." << std::endl;
  
  std::cout << "Gains :: {";
  for (int h = 0; h < numofhistos; ++h) {
    std::cout << avgGains[h];
    if (h != numofhistos - 1) std::cout << ", ";
  }
  std::cout << "}." << std::endl;
  
  std::cout << "Gain Errors :: {";
  for (int h = 0; h < numofhistos; ++h) {
    std::cout << gainUncertainties[h];
    if (h != numofhistos - 1) std::cout << ", ";
  }
  std::cout << "}." << std::endl;
  
  
	breakDownGraph->SetTitle("SiPM breakdown voltage");
	breakDownGraph->GetXaxis()->SetTitle("Bias voltage [V]");
  breakDownGraph->GetYaxis()->SetTitle("Gain [a.u.]");
#ifdef prakharMode
  breakDownGraph->GetYaxis()->SetTitleOffset(1.0);
  breakDownGraph->GetYaxis()->SetTitleSize(0.05);
  breakDownGraph->GetXaxis()->SetTitleOffset(0.9);
	breakDownGraph->GetXaxis()->SetTitleSize(0.05);
#endif

	f2 = new TF1("f2","pol1",voltages[0] - 4.5*extrap_to_zero,voltages[numofhistos-1]);		//linear fit
	f2->SetParameter(0,p0mean);
	f2->SetParameter(1,p1mean);
	breakDownGraph->Fit("f2","R+Q");
	p0 = f2->GetParameter(0);
	p1 = f2->GetParameter(1);
	p0err = f2->GetParError(0);
	p1err = f2->GetParError(1);
	chi2ndf = f2->GetChisquare()/f2->GetNDF();
	//Vbd = -1.0 * p0/p1;
	Vbd = Vbd_mean;
	Vbd_compensated = Vbd + (25 - avgTemperature)*0.034;  //from SP14160-1315PS datasheet

	std::ostringstream out;
	out.precision(3);

	std::string caption1;
	out << std::fixed << "V_{bd}: " << Vbd << "V @ ";
	caption1+= out.str();
	out.str("");
	out.precision(1);
	out << std::fixed << avgTemperature << "#circC";
	caption1+= out.str();

	out.str("");
	std::string caption2;
	out.precision(3);
	out << std::fixed << "V_{bd}: " << Vbd_compensated << " #pm " << Vbd_uncertainty << "V @ 25#circC";
	caption2+= out.str();


	out.str("");
  char caption3_base[100];
  snprintf(caption3_base, 100, "Slope [Gain/V]: %.1f #pm %.1f", p1, p1err);
  std::string caption3(caption3_base);
	caption3+= out.str();

	out.str("");
	std::string caption4;
  char chi2_float[30];
  snprintf(chi2_float, 30, "%.1f", chi2ndf);
	out << std::fixed << "#chi^{2}/NDF: " << chi2_float;
	caption4+= out.str();




  
	canvas = new TCanvas("SiPMwaveform","SiPM waveform",2000,1000);
	canvas->Divide(3,2);
	for(int i=0;i<6 && i<numofhistos;i++){
		canvas->cd(i+1);
//    histos[i]->Draw();
		histos_without_bg[i]->Draw();
	}
	canvas->Update();
	// std::string outfile = "../data/" + cdir +"/SPS/plots/sipm" + sipmid + "_part1.png";
	// canvas->SaveAs(outfile.c_str());
	snprintf(buffer,200,"plots/%s@%d_%dpart1.pdf", sipmid.c_str(),usedpeaks,atoi((argv[4])));
	canvas->SaveAs(buffer);
	delete canvas;

	canvas = new TCanvas("SiPMwaveform","SiPM waveform",2000,1000);
	canvas->Divide(4,2);
	for(int i=6;i<numofhistos;i++){
		canvas->cd(i-5);
		histos_without_bg[i]->Draw();
	}
	canvas->cd(6);

	breakDownGraph->Draw("AP");
#ifndef prakharMode
  breakDownGraph->GetYaxis()->SetNdivisions(507);
  breakDownGraph->GetYaxis()->SetTitleOffset(1.1);
  breakDownGraph->GetYaxis()->SetTitleSize(0.05);
  breakDownGraph->GetXaxis()->SetTitleOffset(1.0);
  breakDownGraph->GetXaxis()->SetTitleSize(0.05);
  breakDownGraph->GetXaxis()->SetLabelSize(0.05);
  breakDownGraph->GetYaxis()->SetLabelSize(0.05);
#endif


  TLatex *label = new TLatex();
	label->SetNDC();
	label->SetTextFont(1);
	label->SetTextColor(1);
	label->SetTextSize(0.05);
	label->SetTextAlign(22);
	label->SetTextAngle(0);
	label->DrawLatex(0.5, 0.85, caption1.c_str());
	label->DrawLatex(0.5, 0.80, caption2.c_str());
	label->DrawLatex(0.5, 0.75, caption3.c_str());
	label->DrawLatex(0.5, 0.70, caption4.c_str());


  canvas->Update();
  canvas->cd(7);
//  double minax = gPad->GetUxmin() + 0.3;
//  double maxax = gPad->GetUxmax() - 0.3;
  double minax = 38.2;
  double maxax = 38.4;
  uncVBD->GetXaxis()->SetRangeUser(minax, maxax);
  
  
	uncVBD->Draw();
	//	outfile = "../data/" + cdir  +"/SPS/plots/sipm" + sipmid +  "_part2.png";
	//	canvas->SaveAs(outfile.c_str());
  
  f3->GetXaxis()->SetLimits(minax, maxax);
  f3->SetNpx(1000);
  
	snprintf(buffer,200,"plots/%s@%d_%dpart2.pdf",sipmid.c_str(),usedpeaks,atoi((argv[4])));
	canvas->SaveAs(buffer);
	delete canvas;
  
  
  
  // Draw sample plot for analysis note -- RYAN HAMILTON
  int iplot = 3;
  TCanvas* canvas_inset = new TCanvas("canvas_inset","canvas_inset",900,600);
  gPad->SetTicks(1,1);
  gStyle->SetOptStat(0);
  gPad->SetRightMargin(0.03);
  gPad->SetLeftMargin(0.10);
  gPad->SetBottomMargin(0.08);
#ifndef prakharMode
  gPad->SetRightMargin(0.03);
#endif
  
  TGaxis::SetMaxDigits(3);
  histos[iplot]->SetTitle(";ADC Waveform Integral [A.U.];Raw Counts");
  histos[iplot]->GetYaxis()->SetNdivisions(505);
  histos[iplot]->GetXaxis()->SetNdivisions(406);
  histos[iplot]->GetYaxis()->SetTitleSize(0.05);
  histos[iplot]->GetXaxis()->SetTitleOffset(1.0);
  histos[iplot]->GetXaxis()->SetTitleSize(0.05);
  histos[iplot]->GetYaxis()->SetTitleOffset(1);
  histos[iplot]->GetXaxis()->SetLabelSize(0.05);
  histos[iplot]->GetYaxis()->SetLabelSize(0.05);
  histos_without_bg[iplot]->SetTitle(";ADC Waveform Integral [A.U.];Counts (Background Subtracted)");
//  histos_without_bg[iplot]->GetYaxis()->SetTitleSize(0.05);
//  histos_without_bg[iplot]->GetXaxis()->SetTitleOffset(1.0);
//  histos_without_bg[iplot]->GetXaxis()->SetTitleSize(0.05);
//  histos_without_bg[iplot]->GetXaxis()->SetLabelSize(0.05);
//  histos_without_bg[iplot]->GetYaxis()->SetLabelSize(0.05);
#ifndef prakharMode
  histos[iplot]->GetXaxis()->SetTitleOffset(1.0);
  histos[iplot]->GetYaxis()->SetTitleOffset(1.5);
  histos[iplot]->SetStats(0);
  histos[iplot]->GetYaxis()->SetNdivisions(507);
  histos[iplot]->GetYaxis()->SetTitleOffset(1.1);
  histos[iplot]->GetYaxis()->SetTitleSize(0.15);
  histos[iplot]->GetXaxis()->SetTitleOffset(1.0);
  histos[iplot]->GetXaxis()->SetTitleSize(0.15);
  histos[iplot]->GetXaxis()->SetLabelSize(0.15);
  histos[iplot]->GetYaxis()->SetLabelSize(0.15);
  
  histos_without_bg[iplot]->GetXaxis()->SetTitleOffset(1.0);
  histos_without_bg[iplot]->GetYaxis()->SetTitleOffset(1.5);
  histos_without_bg[iplot]->SetStats(0);
  histos_without_bg[iplot]->GetYaxis()->SetNdivisions(507);
  histos_without_bg[iplot]->GetYaxis()->SetTitleOffset(1.1);
  histos_without_bg[iplot]->GetYaxis()->SetTitleSize(0.05);
  histos_without_bg[iplot]->GetXaxis()->SetTitleOffset(1.0);
  histos_without_bg[iplot]->GetXaxis()->SetTitleSize(0.05);
  histos_without_bg[iplot]->GetXaxis()->SetLabelSize(0.05);
  histos_without_bg[iplot]->GetYaxis()->SetLabelSize(0.05);
#endif
  
  // Plot fit peaks again
  
//  spectrum[iplot] = new TSpectrum(maxpeaks);
//  backgrounds[iplot] = (TH1D*)spectrum[iplot]->Background(histos[iplot],20,"BackOrder2,backsmoothing3");
//  histos_without_bg[iplot] = (TH1D*) histos[iplot]->Clone();
//  histos_without_bg[iplot]->Add(histos[iplot],backgrounds[iplot],1,-1);
  int nofpeaks = spectrum[iplot]->Search(histos_without_bg[iplot],5,"new",0.2);    //search of the SPS peaks
  double* peaks = spectrum[iplot]->GetPositionX();      //get peak values
  std::sort(peaks,peaks+nofpeaks);          //order is important because we use the first peaks
  double* means = new double[nofpeaks];
  double* sigmas = new double[nofpeaks];
  TH1* meanhisto  = new TH1D("Mean values", "Mean values", maxpeaks, 0.5, maxpeaks+0.5);
  meanhisto->SetStats(0);
  
  double fitRange = ((peaks[1]-peaks[0])*fitWidth) / 2;
  TF1 *f1[nofpeaks];
  for(int j=0;j<nofpeaks;j++){
    f1[j] = new TF1("f1","gaus",peaks[j]-fitRange,peaks[j]+fitRange);
    f1[j]->SetParameter(1,peaks[j]);
    histos_without_bg[iplot]->Fit("f1","R+Q"); //signal
    means[j] = f1[j]->GetParameter(1);
    sigmas[j] = f1[j]->GetParameter(2);
    meanhisto->SetBinContent(j+1, means[j]);
  }
  
  delete peaks;
  delete[] means;
  delete[] sigmas;
  delete meanhisto;
  
  // Draw main plot
  canvas_inset->cd();
  histos_without_bg[iplot]->GetYaxis()->SetTitle("Counts (Background Subtracted)");
  histos_without_bg[iplot]->Draw("hist");
  for(int j=0;j<nofpeaks;j++) f1[j]->Draw("same");
  //  canvas_inset->Update();
  //  double range[2][2] = {
  //    {gPad->GetUxmin(), gPad->GetUymin()},
  //    {gPad->GetUxmax(), gPad->GetUymax()}
  //  };
  
  
  TLine* zeroline = new TLine();
  zeroline->SetLineColor(kGray+2);
  zeroline->SetLineStyle(7);
  zeroline->DrawLine(histos_without_bg[iplot]->GetXaxis()->GetXmin(), 0,
                     histos_without_bg[iplot]->GetXaxis()->GetXmax(), 0);
  
  // Draw legend
  backgrounds[iplot]->SetLineColor(kGray + 2);
  backgrounds[iplot]->SetFillColorAlpha(kGray + 2, 0.5);
  
  TLegend* leg = new TLegend(0.6, 0.17, 0.85, 0.38);
  leg->SetTextSize(0.04);
  leg->SetLineWidth(0);
  leg->AddEntry(histos_without_bg[iplot], "Data", "l");
  leg->AddEntry(backgrounds[iplot], "Landau-Gauss BG", "f");
  leg->AddEntry(f1[0], "Gaussian Peak Fits", "l");
  leg->Draw();
  
  // *-------------------- Hist with Landau-Gauss BG
  // Draw small inset
  TPad *pad1 = new TPad("p1","p1",.41,.38,
                        0.99 - gPad->GetRightMargin(),
                        0.97 - gPad->GetTopMargin());
  pad1->Draw();
  pad1->SetRightMargin(0.11);
  pad1->SetTopMargin(0.07);
  pad1->cd();
  pad1->SetFillStyle(4000);
//  pad1->SetFrameFillStyle(4000);
//  pad1->DrawFrame(range[0][0], range[1][0], range[0][1], range[1][1]);
//  pad1->DrawFrame(range[0][0], range[0][1], range[1][0], range[1][1]);
  histos[iplot]->GetYaxis()->SetRangeUser(-1800, 24000);
  histos[iplot]->Draw("hist");
  backgrounds[iplot]->Draw("hist same");
  zeroline->DrawLine(histos[iplot]->GetXaxis()->GetXmin(), 0,
                     histos[iplot]->GetXaxis()->GetXmax(), 0);
  
  
//  canvas_solo->cd();
  bool inset = true;
#ifndef prakharMode
  // Draw some text giving info on the setup
  drawText("#bf{Debrecen} SiPM Test Setup @ #bf{Yale}", gPad->GetLeftMargin(), 0.91, false, kBlack, 0.04);
  drawText("#bf{ePIC} Test Stand", gPad->GetLeftMargin(), 0.955, false, kBlack, 0.04);
  drawText("Hamamatsu #bf{SP14160-1315PS}", 1 - gPad->GetRightMargin(), 0.95, true, kBlack, 0.045);
//  drawText(Form("Tray ID #%s",sipmid.substr(0,11).c_str()), 1 - gPad->GetRightMargin(), 0.91, true, kBlack, 0.035);
#endif
  
  drawText("Single Photon Spectrum", 0.86, 0.8 + 0.05 * inset, true, kBlack, 0.055);
  drawText(Form("V_{op} = %.2f V", voltages[iplot]), 0.86, 0.72 + 0.05 * inset, true, kBlack, 0.055);
//  drawText(Form("Gain %.1f at V_{op} = %.2f V", avgGains[iplot], voltages[iplot]), 0.89, 0.72 + 0.05 * inset, true, kBlack, 0.055);
  TLatex* refernce_tex = new TLatex();
// refernce_tex = drawText(Form("SiPM (%s,%s)",sipmid.substr(12,2).c_str(),sipmid.substr(15,2).c_str()), 0.89, 0.64 + 0.05 * inset, true, kBlack, 0.055);

  
  snprintf(buffer,200,"plots/%s@sampleSPS_voltage%i.pdf", sipmid.c_str(), iplot);
  canvas_inset->SaveAs(buffer);
  
  
  
  
  
  
  // *-------------------- Extrapolation to get breakdown voltage
  
  TCanvas* canvas_ratio = new TCanvas("canvas_ratio","canvas_ratio",900,600);
  gPad->SetRightMargin(0.03);
  gPad->SetLeftMargin(0.10);
  
  TPad* pads[2];
  pads[0] = buildPad("rpad0", 0, 0.3, 1.0, 1.0, 0.1, 0.03, 0.00, 0.05);
  pads[1] = buildPad("rpad1", 0, 0.0, 1.0, 0.3, 0.1, 0.03, 0.25, 0.00);
  
#if 1
  // Array of gains and voltages from lower range fits
  const int n_lowervoltages = 12;
  double lower_voltages[n_lowervoltages] = {
    39.564, 39.864, 39.644, 39.944, 40.244, 40.544, 40.844,
    39.603, 39.903, 40.203, 40.503, 40.803
  };
  double lower_gains[n_lowervoltages] = {
    164.766, 196.283, 175.529, 203.647, 234.002, 263.035, 291.974,
    170.346, 201.848, 230.443, 259.508, 288.914
  };
  double lower_voltages_error[n_lowervoltages] = {
    0.002, 0.002, 0.002, 0.002, 0.002, 0.002, 0.002,
    0.002, 0.002, 0.002, 0.002, 0.002
  };
  double lower_gains_error[n_lowervoltages] = {
    0.602758, 0.430199, 0.83807, 0.036735, 0.381592, 0.621811, 0.306609,
    2.28941, 0.499176, 0.169483, 0.45589, 0.578776
  };
  int num_peaks[n_lowervoltages] = {
    3, 3, 3, 3, 3, 4, 4, 
    3, 3, 3, 4, 4
  };
#else
  const int n_lowervoltages = 11;
  double lower_voltages[n_lowervoltages] = {
    39.564, 39.864, 39.944, 40.244, 40.544, 40.844,
    39.603, 39.903, 40.203, 40.503, 40.803
  };
  double lower_gains[n_lowervoltages] = {
    165.278, 194.133, 203.555, 233.982, 263.34, 291.873,
    170.848, 201.751, 230.452, 258.846, 289.045
  };
  double lower_voltages_error[n_lowervoltages] = {
    0.002, 0.002, 0.002, 0.002, 0.002, 0.002,
    0.002, 0.002, 0.002, 0.002, 0.002
  };
double lower_gains_error[n_lowervoltages] = {
    1.732, 0.0570616, 0.118161, 1.01359, 0.389653, 0.543302,
    0.951289, 1.17768, 0.298887, 0.607132, 1.37807
  };
#endif
  
  
  
  
  TGraphErrors* lower_vbd_graph = new TGraphErrors(n_lowervoltages,
                                             lower_voltages, lower_gains,
                                             lower_voltages_error, lower_gains_error);
  lower_vbd_graph->SetMarkerStyle(53);
//  lower_vbd_graph->SetMarkerSize(2);
  lower_vbd_graph->SetMarkerColor(kGray + 2);
  
  
  // Interpolation
#ifndef prakharMode
  gPad->SetRightMargin(0.03);
  gPad->SetLeftMargin(0.1);
  gPad->SetTicks(1,1);
#endif
  
  pads[0]->cd();
  TMultiGraph* total_graph = new TMultiGraph();
  total_graph->SetTitle("");
  // Settings to plot axis down to V_bd plot baseline
  if (extrap_to_zero) {
    total_graph->GetXaxis()->SetLimits(Vbd_compensated - 1.50, voltages[numofhistos-1] + 0.25);
    total_graph->GetYaxis()->SetRangeUser(-120, 1.1*avgGains[numofhistos-1]);
  }
  
  
  breakDownGraph->SetMarkerColor(kBlue);
  breakDownGraph->SetMarkerStyle(20);
//  breakDownGraph->SetMarkerSize(2);
  total_graph->Add(breakDownGraph, "P");
  total_graph->Add(lower_vbd_graph, "P");
  
  total_graph->GetYaxis()->SetTitleOffset(0.9);
  
  total_graph->GetXaxis()->SetTitle(breakDownGraph->GetXaxis()->GetTitle());
  total_graph->GetYaxis()->SetTitle(breakDownGraph->GetYaxis()->GetTitle());
  total_graph->Draw("A");
  
  TLine* zero_line = new TLine();
  if (extrap_to_zero) {
    zero_line->SetLineColor(kGray+1);
    zero_line->SetLineStyle(7);
    gPad->Update();
    zero_line->DrawLine(gPad->GetUxmin(), 0,
                        gPad->GetUxmax(), 0);
  }
  
  
  
  
  
  label = new TLatex();
  label->SetNDC();
  label->SetTextFont(refernce_tex->GetTextFont());
  label->SetTextColor(1);
  label->SetTextSize(0.065);
  label->SetTextAlign(11);
  label->SetTextAngle(0);
  label->DrawLatex(0.18, 0.86, caption1.c_str());
  label->DrawLatex(0.18, 0.78, caption2.c_str());
  label->DrawLatex(0.18, 0.70, caption3.c_str());
  label->DrawLatex(0.18, 0.62, caption4.c_str());
  
  TLegend* leg2 = new TLegend(0.65, 0.25, 0.95, 0.5);
  leg2->SetLineWidth(0);
  leg2->SetTextSize(0.056);
  leg2->AddEntry(breakDownGraph, "Included Data", "p");
  leg2->AddEntry(lower_vbd_graph, "Excluded Data", "p");
  leg2->AddEntry(f1[0], "Fit", "l");
  leg2->Draw();
  
#ifndef prakharMode
  // Draw some text giving info on the setup
  drawText("#bf{Debrecen} SiPM Test Setup @ #bf{Yale}", gPad->GetLeftMargin(), 0.91, false, kBlack, 0.04);
  drawText("#bf{ePIC} Test Stand", gPad->GetLeftMargin(), 0.955, false, kBlack, 0.04);
  drawText("Hamamatsu #bf{SP14160-1315PS}", 1 - gPad->GetRightMargin(), 0.95, true, kBlack, 0.045);
  drawText(Form("Tray ID #%s",sipmid.substr(0,11).c_str()), 1 - gPad->GetRightMargin(), 0.91, true, kBlack, 0.035);
#endif
  
//  drawText(Form("SiPM (%s,%s)",sipmid.substr(12,2).c_str(),sipmid.substr(15,2).c_str()), 0.15, 0.55, false, kBlack, 0.055);
  
  
  // Construct ratio
  std::vector<double> ratios_good;
  std::vector<double> ratios_good_error;
  for (int h = 0; h < numofhistos; ++h) {
    double fitval = f2->Eval(voltages[h]);
    ratios_good.push_back(100 * (avgGains[h] - fitval) / fitval);
    ratios_good_error.push_back(100 * gainUncertainties[h] / fitval);
  }
  
  TGraphErrors* good_vbd_ratio = new TGraphErrors(numofhistos,
                                                  voltages, ratios_good.data(),
                                                  voltageUncertainties, ratios_good_error.data());
  good_vbd_ratio->SetMarkerColor(kBlue);
  good_vbd_ratio->SetLineColor(kBlue);
  good_vbd_ratio->SetMarkerStyle(20);
  
  
  std::vector<double> ratios_lower;
  std::vector<double> ratios_lower_error;
  for (int h = 0; h < n_lowervoltages; ++h) {
    double fitval = f2->Eval(lower_voltages[h]);
    ratios_lower.push_back(100 * (lower_gains[h] - fitval) / fitval);
    ratios_lower_error.push_back(100 * lower_gains_error[h] / fitval);
  }
  
  TGraphErrors* lower_vbd_ratio = new TGraphErrors(n_lowervoltages,
                                                   lower_voltages, ratios_lower.data(),
                                                   lower_voltages_error, ratios_lower_error.data());
  lower_vbd_ratio->SetMarkerStyle(53);
  lower_vbd_ratio->SetMarkerColor(kGray + 2);
  lower_vbd_ratio->SetLineColor(kGray + 2);
  
  TGaxis::SetMaxDigits(5);
  
  // Construct multigraph for ratio plot
  pads[1]->cd();
  TMultiGraph* total_ratio = new TMultiGraph();
  total_ratio->Add(good_vbd_ratio, "P");
  total_ratio->Add(lower_vbd_ratio, "P");
  
  // Format the final graph
  total_ratio->GetYaxis()->SetNdivisions(505);
  total_ratio->GetYaxis()->SetLabelSize(0.11);
  total_ratio->GetYaxis()->SetTitleSize(0.12);
  total_ratio->GetYaxis()->SetTickLength(0.04);
  total_ratio->GetYaxis()->SetTitleOffset(0.37);
  total_ratio->GetXaxis()->SetLabelSize(0.11);
  total_ratio->GetXaxis()->SetTitleSize(0.12);
  total_ratio->GetXaxis()->SetTitleOffset(0.9);
  total_ratio->GetXaxis()->SetTickLength(0.07);
  
  total_ratio->GetXaxis()->SetLimits(pads[0]->GetUxmin(), pads[0]->GetUxmax());
  total_ratio->GetYaxis()->SetRangeUser(-5, 2.5);
  
  total_ratio->GetXaxis()->SetTitle(breakDownGraph->GetXaxis()->GetTitle());
  total_ratio->GetYaxis()->SetTitle("Deviation [%]");
  total_ratio->Draw("A");
  
  TLine* nominal_line = new TLine();
  nominal_line->SetLineColor(kRed);
  nominal_line->SetLineStyle(3);
  
  nominal_line->DrawLine(pads[0]->GetUxmin(), 0,
                         pads[0]->GetUxmax(), 0);
  
  
  snprintf(buffer,200,"plots/%s_breakdown_extrap.pdf", sipmid.c_str());
  canvas_ratio->SaveAs(buffer);
  
  
  
  
  // *-------------------- VBD Uncertainty variations histogram
  
  TCanvas* canvas_solo = new TCanvas("canvas_solo","canvas_solo",900,600);
  gPad->SetRightMargin(0.03);
  gPad->SetLeftMargin(0.10);
  
  gStyle->SetOptStat(0);
#ifndef prakharMode
  gPad->SetRightMargin(0.03);
  gPad->SetBottomMargin(0.11);
  gPad->SetTicks(1,1);
#endif
  
  
  
  uncVBD->SetTitle(";Variation V_{bd}^{SPS};Variation Counts");
#ifndef prakharMode
  uncVBD->SetTitleOffset(1.1);
  uncVBD->GetYaxis()->SetTitleOffset(1.0);
  uncVBD->GetYaxis()->SetTitleSize(0.05);
  uncVBD->GetXaxis()->SetTitleOffset(1.0);
  uncVBD->GetXaxis()->SetTitleSize(0.05);
  uncVBD->GetXaxis()->SetLabelSize(0.05);
  uncVBD->GetYaxis()->SetLabelSize(0.05);
#endif
//  uncVBD->GetXaxis()->SetLimits(uncVBD->GetMean() - 0.2, uncVBD->GetMean() + 0.2);
  // Use a separate hist to control the x axis range
  TH1D* control_range = new TH1D("hRange","",1, 37.68, 37.82);
  control_range->GetXaxis()->SetTitle(uncVBD->GetXaxis()->GetTitle());
  control_range->GetYaxis()->SetTitle(uncVBD->GetYaxis()->GetTitle());
  control_range->GetYaxis()->SetRangeUser(0, uncVBD->GetMaximum() * 1.1);
  control_range->GetYaxis()->SetNdivisions(505);
  control_range->GetYaxis()->SetTitleSize(0.04);
  control_range->GetXaxis()->SetTitleOffset(1.0);
  control_range->GetXaxis()->SetTitleSize(0.04);
  control_range->GetXaxis()->SetLabelSize(0.04);
  control_range->GetYaxis()->SetLabelSize(0.04);
  control_range->SetStats(0);
  control_range->Draw("hist");
  
  uncVBD->SetStats(0);
  uncVBD->Draw("hist same");
  f3->Draw("same");
  
//  zeroline->SetLineColor(kGray+2);
//  zeroline->SetLineStyle(7);
//  gPad->Update();
//  zeroline->DrawLine(gPad->GetUxmin(), 0, gPad->GetUxmax(), 0);
  
#ifndef prakharMode
  // Draw some text giving info on the setup
  drawText("#bf{Debrecen} SiPM Test Setup @ #bf{Yale}", gPad->GetLeftMargin(), 0.91, false, kBlack, 0.04);
  drawText("#bf{ePIC} Test Stand", gPad->GetLeftMargin(), 0.955, false, kBlack, 0.04);
  drawText("Hamamatsu #bf{SP14160-1315PS}", 1 - gPad->GetRightMargin(), 0.95, true, kBlack, 0.045);
  drawText(Form("Tray ID #%s",sipmid.substr(0,11).c_str()), 1 - gPad->GetRightMargin(), 0.91, true, kBlack, 0.035);
#endif
  
//  refernce_tex = drawText(Form("SiPM (%s,%s)",sipmid.substr(12,2).c_str(),sipmid.substr(15,2).c_str()), 0.92, 0.8, true, kBlack, 0.055);
  drawText(Form("#sigma_{SPS fit} = %.3f V", uncVBD->GetStdDev()), 0.18, 0.85, false, kBlack, 0.055);
//  drawText(Form("#chi^{2}/NDF = %.3f", f3->GetChisquare()/f3->GetNDF()), 0.18, 0.75, false, kBlack, 0.055);
  
  snprintf(buffer,200,"plots/%s@sampleSPS_error_%i.pdf",sipmid.c_str(),atoi((argv[4])));
  canvas_solo->SaveAs(buffer);
  
  

	// outfile = "../data/" + cdir +"/SPS/result/SPS_result.txt";
	// std::ofstream resultfile(outfile.c_str(), std::ios_base::app);
	//sprintf(buffer,"/home/user/meas_data/%s/SPS/result/%s_SPS_result.txt", argv[2],argv[2]);
	snprintf(buffer,200,"data/SPS_result.txt");
	std::ofstream resultfile(buffer, std::ios_base::app);
	if (resultfile.is_open())
	{
		resultfile <<"TRAY ID: " << argv[2] << std::endl;
		resultfile <<"SiPM ID: " << sipmid << std::endl;
		resultfile << caption1 << std::endl;
		resultfile << caption2 << std::endl;
		resultfile << caption3 << std::endl;
		resultfile << caption4 << std::endl;
		resultfile << "used peaks "<<usedpeaks<< std::endl;
		resultfile << "fit width "<<atoi(argv[4])<< std::endl;
		resultfile << "Gain @ V_{bd}(25^{#circ}C) + 4V: " << p1 * (Vbd_compensated + 4.0) + p0 << std::endl;
		out.str("");
		out.precision(3);
		out << std::fixed << "Average temperature: " << avgTemperature << " +/- " << Temperature_uncertainty << "C";
		resultfile << out.str() << std::endl << std::endl << std::endl;
		resultfile.close();
	}
	else std::cout << "Unable to open result file!";

	// outfile = "../data/" + cdir +"/SPS/result/SPS_result_onlynumbers.txt";
	// std::ofstream resultfile2(outfile.c_str(), std::ios_base::app);
	snprintf(buffer,200,"data/SPS_result_onlynumbers.txt");
	std::ofstream resultfile2(buffer, std::ios_base::app);
	if (resultfile2.is_open())
	{
		resultfile2 << sipmid << " "<<usedpeaks <<" " <<atoi((argv[4]))<<" "<< Vbd << " " << avgTemperature << " " << Temperature_uncertainty
		<< " " << Vbd_compensated << " " << Vbd_uncertainty  << " " << chi2ndf << " " << p0mean << " " << p1mean << " " << histos_without_bg[numofhistos - 1]->GetEntries() << std::endl; 
		resultfile2.close();
	}
	else std::cout << "Unable to open result file!";


	return 0;
}
