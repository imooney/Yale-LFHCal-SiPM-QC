//  *--
//  sipm_batch_summary_sheet.cpp
//  
//  Produces a summary sheet of relevant
//  plots to summarize a tray of SiPMs tested
//  with the Debrecen designed testing setup
//  stationed at Yale.
//
//  Changelog ::
//    - 10/19/25    : Created by Ryan Hamilton
//    - 05/21/2026  : Some functionality moved to compare_robot_cassette
//  *--

#include "global_vars.hpp"
#include "SiPMDataReader.hpp"
#include "sipm_analysis_helper.hpp"
#include "../utils/stylePrakhar.h"


// preprocessor to switch the plot style for formal paper plots
#define paperplot


//========================================================================== Global Variables

// Some helpful label strings
const char string_tempcorr[2][50] = {"#color[2]{#bf{NOT}} Temperature corrected to 25C","Temperature corrected to 25C"};
const char string_tempcorr_short[2][10] = {"","_25C"};

const char string_testmode[2][10] = {"cass","robot"};

char string_dark_current_types[2][10] = {"4above","3below"};
char string_dark_current_types_long[2][20] = {"V_{bd} + 4","V_{bd} - 3"};

// Global plot objects
TCanvas* gCanvas_solo;
TCanvas* gCanvas_double;
std::vector<std::vector<TPad*> > cpads;

// Static plot limit controls
double voltplot_limits_static[2] = {36.95, 39.3};
double diffplot_limits_static[2] = {-0.48, 0.48};
double darkcurr_limits[2] = {0, 35};

//========================================================================== Forward declarations

// V_Breakdown and V_peak distributions
void makeHist_IV_Vpeak(bool flag_run_at_25_celcius = true);
void makeHist_SPS_Vbreakdown(bool flag_run_at_25_celcius = true);

// Indexed plots to display test data for each individial tray
void makeIndexSeries(bool flag_run_at_25_celcius = true);
void makeIndexDifference(bool flag_run_at_25_celcius = true);
void makeCorrelationIVSPS(std::string tray, bool flag_run_at_25_celcius = true);
void makeIndexTemperature(bool include_error_bands = true);

// Indexed plots to display test data over all available trays together
void makeIndexedTray(bool flag_run_at_25_celcius = true,
                     bool draw_legends = true);
void makeIndexedOutliers(bool flag_run_at_25_celcius = true);
void makeCorrelationVbrOutliers(bool flag_run_at_25_celcius = true);

// Heat maps of test results for SiPM tray, cassette test location
void makeTrayMapVpeak(bool flag_run_at_25_celcius = true);
void makeTrayMapVbreakdown(bool flag_run_at_25_celcius = true);
void makeTestMapVpeak(bool flag_run_at_25_celcius = true);
void makeTestMapVbreakdown(bool flag_run_at_25_celcius = true);
void makeTrayMapOutliership(bool flag_run_at_25_celcius = true);

// Dark current analysis
void makeHist_DarkCurrent();


//========================================================================== Macro Main

// Main macro method: generate SiPM data
void sipm_batch_summary_sheet(const char* traylist_identifier = "production") {
  
  // TODO stat directories
  
  SiPMDataReader* reader = new SiPMDataReader();
  gErrorIgnoreLevel = kWarning;
  
  // Read in trays to treat as current batch
  reader->SetSubDirectory(traylist_identifier);
  reader->ReadFile(Form("../data/batch_traylist_%s.txt",traylist_identifier));
  
  // Read IV and SPS data
  reader->ReadDataIV();
  reader->ReadDataSPS();
  
  // Initialize canvases
  gCanvas_solo = new TCanvas();
  gCanvas_double = new TCanvas();
  gStyle->SetOptStat(0);
  
  
  // Paper specific style settings
#ifdef paperplot
  countSiPMsAllTrays(true);
//  setPrakharStyle();
#endif
  

  // Test averaging methods
//  int tray_index = 0;
//  std::cout << "Average V_peak for tray " << gReader->GetTrayStrings()->at(tray_index) << " \t\t:: " << getAvgVpeak(tray_index, false) << std::endl;
//  std::cout << "Average V_peak (25C) for tray " << gReader->GetTrayStrings()->at(tray_index) << " \t:: " << getAvgVpeak(tray_index, true) << std::endl;
//  std::cout << "Average V_bd for tray " << gReader->GetTrayStrings()->at(tray_index) << " \t\t:: " << getAvgVbreakdown(tray_index, false) << std::endl;
//  std::cout << "Average V_bd (25C) for tray " << gReader->GetTrayStrings()->at(tray_index) << " \t:: " << getAvgVbreakdown(tray_index, true);
//  std::cout << " (" << t_red << countOutliersVbreakdown(tray_index, true) << t_def << " Outliers beyond tray avg +/-" << declare_Vbd_outlier_range << "V)" << std::endl;
//  
//  std::cout << "For all trays ::" << std::endl;
//  std::cout << "Average V_peak for all trays \t\t\t:: " << getAvgVpeakAllTrays(false) << std::endl;
//  std::cout << "Average V_peak for all trays (25C) \t\t:: " << getAvgVpeakAllTrays(true) << std::endl;
//  std::cout << "Average V_bd for all trays \t\t\t:: " << getAvgVbreakdownAllTrays(false) << std::endl;
//  std::cout << "Average V_bd for all trays (25C) \t\t:: " << getAvgVbreakdownAllTrays(true) << std::endl;
  
  int n_trays = gReader->GetTrayStrings()->size();
  for (int i_tray = 0; i_tray < n_trays; ++i_tray) {
    std::cout << "Average V_bd (25C) for tray " << gReader->GetTrayStrings()->at(i_tray) << " \t:: " << getAvgVbreakdown(i_tray, true);
    std::cout << " (" << t_mgn << countOutliersVpeak(i_tray, true) << t_def << " Outliers beyond tray avg +/-" << declare_Vbd_outlier_range << "V)" << std::endl;
  }
  std::cout << "Total outliers :: \033[31m" << countOutliersVpeak(-1, true) << "\033[39m" << std::endl;
  
  // Make series at ambient temp and 25C corrected
  makeIndexSeries(true);
  makeIndexSeries(false);
  makeIndexTemperature();
  makeIndexDifference(true);
  makeIndexDifference(false);
//  
//  makeHist_DarkCurrent();
//  
//  // Make 2D mappings to invesitage strange deviations
//  makeTrayMapVpeak();
//  makeTrayMapVbreakdown();
//  makeTestMapVpeak();
//  makeTestMapVbreakdown();
//  
//  makeTrayMapVpeak(false);
//  makeTrayMapVbreakdown(false);
//  makeTestMapVpeak(false);
//  makeTestMapVbreakdown(false);
  
  
  std::string tray_to_correlate = "250821-1305";
  makeCorrelationIVSPS(tray_to_correlate,false);
  makeCorrelationIVSPS(tray_to_correlate,true);
  
  makeTrayMapOutliership();
  
  
  // Write data in a format easily transferrable to a spreadsheet
  // Negative input: Write for all trays
  gReader->WriteCompressedFile(-1);
  
//  // Plots with a summary of all trays to date
  makeIndexedTray(true);
  makeIndexedOutliers(true);
  makeCorrelationVbrOutliers(true);
}// End of sipm_batch_summary_sheet::main



//========================================================================== Solo plot generating Macros: Histograms of Result Data

// Construct histograms of IV V_peak for the trays in storage
// Accesses data via global pointers in the header file
//
// TODO return TObjectArray for summary sheet
void makeHist_IV_Vpeak(bool flag_run_at_25_celcius) {
  
  // Set up canvas
  gCanvas_solo->Clear();
  gCanvas_solo->SetCanvasSize(800, 600);
  gPad->SetLeftMargin(0.1);
  gPad->SetRightMargin(0.03);
  gPad->SetTicks(1,1);
  gPad->SetTopMargin(0.1);
  
  // Iterate over all available data
  const int n_trays = gReader->GetIV()->size();
  for (int i_tray = 0; i_tray < n_trays; ++i_tray) {
    std::string c_tray_string = gReader->GetTrayStrings()->at(i_tray);
    
    // Initialize histograms
//    TH1D* hist_IV = new TH1D(Form("hist_IV_%s",c_tray_string.c_str()),
//                             ";V_{bd} [V];Count of SiPMs",
//                             )
    
    
    
    
    // plot histograms
    
    //save histograms
    
    
  }// End of loop over trays
  
  return;
}



// Construct histograms of IV V_breakdown for the trays in storage
// Accesses data via global pointers in the header file
//
// TODO return TObjectArray for summary sheet
void makeHist_IV_Vbreakdown(bool flag_run_at_25_celcius) {
  
  // Make histograms
  
  // plot histograms
  
  //save histograms
  
  return;
}



// Draw a 2D correlation plot of the IV and SPS results of an input tray
void makeCorrelationIVSPS(std::string tray, bool flag_run_at_25_celcius) {
  
  gCanvas_double->Clear();
  gCanvas_double->SetCanvasSize(1000, 500);
  gCanvas_double->Divide(2, 1);
  gCanvas_double->cd(1);
  gPad->SetTicks(1,1);
  gPad->SetLogy(0);
  gPad->SetRightMargin(0.05);
  gPad->SetLeftMargin(0.135);
  gPad->SetBottomMargin(0.085);
  gPad->SetTopMargin(0.075);
#ifdef paperplot
  gPad->SetRightMargin(0.02);
  gPad->SetLeftMargin(0.235);
  gPad->SetBottomMargin(0.17);
  gPad->SetTopMargin(0.02);
#endif
  
  // Keep track of the max difference
  float diff_range[2] = {1e20, -1e20};
  float avg_diff = 0;
  
  // Find the data for the two requested trays from the reader
  int index_1 = -1;
  for (int i_tray = 0; i_tray < gReader->GetTrayStrings()->size(); ++i_tray) {
    if (tray.compare(gReader->GetTrayStrings()->at(i_tray)) == 0) index_1 = i_tray;
  }// End of tray loop
  
  bool failed_to_find_tray = false;
  if (index_1 == -1) {
    std::cerr << "Error in <sipm_batch_summary_sheet::makeCorrelationIVSPS>: input tray data not found." << std::endl;
    failed_to_find_tray = true;
  } if (failed_to_find_tray) return;
  
  // Gather the input data to arrays that can be plotted
  int count_failures_IV = 0;
  std::vector<float> IV_valid;
  std::vector<float>* IV_data;
  if (!flag_run_at_25_celcius) IV_data = gReader->GetIV()->at(index_1)->IV_Vpeak;
  else                         IV_data = gReader->GetIV()->at(index_1)->IV_Vpeak_25C;
  int count_failures_SPS = 0;
  std::vector<float> SPS_valid;
  std::vector<float>* SPS_data;
  if (!flag_run_at_25_celcius) SPS_data = gReader->GetSPS()->at(index_1)->SPS_Vbd;
  else                         SPS_data = gReader->GetSPS()->at(index_1)->SPS_Vbd_25C;
  
  for (int i_sipm = 0; i_sipm < 460; ++i_sipm) {
    bool is_failure = false;
    if (IV_data->at(i_sipm) == -999) {++count_failures_IV; is_failure = true;}
    if (SPS_data->at(i_sipm) == -999) {++count_failures_SPS; is_failure = true;}
    
    if (is_failure) continue;
    
    IV_valid.push_back(IV_data->at(i_sipm));
    SPS_valid.push_back(SPS_data->at(i_sipm));
    
    // Check for new largest difference
    float diff = IV_data->at(i_sipm) - SPS_data->at(i_sipm);
    avg_diff += diff;
    if (diff < diff_range[0]) diff_range[0] = diff;
    if (diff > diff_range[1]) diff_range[1] = diff;
  }// End of SiPM data loop
  
  // Plot a TGraph object of the correlation
  TGraph* graph_correlation = new TGraph(IV_valid.size(), IV_valid.data(), SPS_valid.data());
  
  // Label axes
#ifdef paperplot
  graph_correlation->SetTitle("");
  graph_correlation->GetXaxis()->SetTitle("V_{bd}^{IV} [V]");
  graph_correlation->GetXaxis()->SetTitleOffset(1.1);
  graph_correlation->GetYaxis()->SetTitle("V_{bd}^{SPS} [V]");
#else
  graph_correlation->SetTitle("");
  graph_correlation->GetXaxis()->SetTitle(Form("Tray ##bf{%s} #color[%i]{IV} V_{bd} [V]",
                                               tray.c_str(),color_IV[0]));
  graph_correlation->GetXaxis()->SetTitleOffset(1.1);
  graph_correlation->GetYaxis()->SetTitle(Form("Tray ##bf{%s} #color[%i]{SPS} V_{bd} [V]",
                                               tray.c_str(),color_SPS[0]));
#endif
  
  
  
  
  // Draw
  graph_correlation->SetMarkerColor(color_accent1[0]);
//  graph_correlation->SetMarkerColor(color_warmgray[0]);
  graph_correlation->SetMarkerStyle(20);
#ifdef paperplot
  graph_correlation->GetXaxis()->SetNdivisions(505);
  graph_correlation->GetYaxis()->SetNdivisions(505);
  graph_correlation->GetXaxis()->SetLabelSize(0.055);
  graph_correlation->GetXaxis()->SetTitleSize(0.06);
  graph_correlation->GetXaxis()->SetTitleOffset(1.1);
  graph_correlation->GetYaxis()->SetLabelSize(0.055);
  graph_correlation->GetYaxis()->SetTitleSize(0.06);
  graph_correlation->GetYaxis()->SetTitleOffset(2.0);
#endif
  graph_correlation->Draw("AP");
  
  // Add some lines to help make the correlation more legible
  double min_axis[2] = {
    graph_correlation->GetXaxis()->GetBinLowEdge(graph_correlation->GetXaxis()->GetFirst()),
    graph_correlation->GetYaxis()->GetBinLowEdge(graph_correlation->GetYaxis()->GetFirst())
  };
  double max_axis[2] = {
    graph_correlation->GetXaxis()->GetBinUpEdge(graph_correlation->GetXaxis()->GetLast()),
    graph_correlation->GetYaxis()->GetBinUpEdge(graph_correlation->GetYaxis()->GetLast())
  };
  
  // Line for x = y in the correlation
  TLine* line_equality = new TLine();
  double range_corr[2] = {
    TMath::Max(min_axis[0], min_axis[1]),
    TMath::Min(max_axis[0], max_axis[1])
  };
  line_equality->DrawLine(range_corr[0], range_corr[0], range_corr[1], range_corr[1]);
  
  // Outlier lines
  double avg[2] = {
    getAvgVpeak(index_1, flag_run_at_25_celcius),
    getAvgVbreakdown(index_1, flag_run_at_25_celcius)
  };
  TLine* line_outliers = new TLine();
  line_outliers->SetLineStyle(7);
  line_outliers->SetLineColor(kGray+2);
  line_outliers->DrawLine(avg[0] - declare_Vbd_outlier_range, min_axis[1], avg[0] - declare_Vbd_outlier_range, max_axis[1]);
  line_outliers->DrawLine(avg[0] + declare_Vbd_outlier_range, min_axis[1], avg[0] + declare_Vbd_outlier_range, max_axis[1]);
  line_outliers->DrawLine(min_axis[0], avg[1] - declare_Vbd_outlier_range, max_axis[0], avg[1] - declare_Vbd_outlier_range);
  line_outliers->DrawLine(min_axis[0], avg[1] + declare_Vbd_outlier_range, max_axis[0], avg[1] + declare_Vbd_outlier_range);
  
  // Add a small legend explaining what each item is
  TLegend* correlation_legend = new TLegend(0.2, 0.74, 0.5, 0.86);
  correlation_legend->AddEntry(graph_correlation, "Correlation", "p");
  correlation_legend->AddEntry(line_equality, "Equality", "l");
  correlation_legend->AddEntry(line_outliers, "Mean #pm 50 mV", "l");
  //  correlation_legend->SetLineWidth(0);
  correlation_legend->Draw();
  
  
  
  
  // *------------- Draw 1d histogram projection of hist difference
  
  // Set up a histogram to record the difference between the two correlates
  const int diff_nbin = 20;
  TH1D* hist_diff = new TH1D(Form("IVdiff_robot_cassette_Vbr%s_%s.pdf",
                                  string_tempcorr_short[flag_run_at_25_celcius],
                                  gReader->GetTrayStrings()->at(index_1).c_str()),
#ifdef paperplot
                             ";V_{bd}^{IV} #minus V_{bd}^{SPS} [V];SiPM Counts",
#else
                             Form(";#color[%i]{IV} - #color[%i]{SPS}) V_{bd} [V];Counts",
                                  tray.c_str(),color_IV[0], color_SPS[0]),
#endif
                                  
                             diff_nbin, diff_range[0], diff_range[1]);
  
  // Fill the histogram
  for (int i_sipm = 0; i_sipm < IV_valid.size(); ++i_sipm) {
    hist_diff->Fill(IV_valid[i_sipm] - SPS_valid[i_sipm]);
  }// End of SiPM data loop
  
  gCanvas_double->cd(2);
  gPad->SetTicks(1,1);
  gPad->SetRightMargin(0.05);
  gPad->SetLeftMargin(0.135);
  gPad->SetBottomMargin(0.085);
  gPad->SetTopMargin(0.075);
#ifdef paperplot
  gPad->SetRightMargin(0.02);
  gPad->SetLeftMargin(0.235);
  gPad->SetBottomMargin(0.17);
  gPad->SetTopMargin(0.02);
#endif
  
  hist_diff->GetYaxis()->SetRangeUser(0, hist_diff->GetMaximum()*1.2);
  hist_diff->GetXaxis()->SetTitleOffset(1.1);
  hist_diff->SetLineColor(color_accent1[0]);
  hist_diff->SetFillColorAlpha(color_accent1[0], 0.2);
//  hist_diff->SetLineColor(color_warmgray[0]);
//  hist_diff->SetFillColorAlpha(color_warmgray[0], 0.2);
#ifdef paperplot
  hist_diff->GetXaxis()->SetNdivisions(505);
  hist_diff->GetYaxis()->SetNdivisions(505);
  hist_diff->GetXaxis()->SetLabelSize(0.055);
  hist_diff->GetXaxis()->SetTitleSize(0.06);
  hist_diff->GetXaxis()->SetTitleOffset(1.1);
  hist_diff->GetYaxis()->SetLabelSize(0.055);
  hist_diff->GetYaxis()->SetTitleSize(0.06);
  hist_diff->GetYaxis()->SetTitleOffset(1.4);
#endif
  hist_diff->Draw("hist");
  
  // Avg/Stdev information
  avg_diff /= IV_valid.size();
  TLine* avg_line = new TLine();
  avg_line->SetLineColor(color_coolgray[1]);
  avg_line->SetLineStyle(7);
  avg_line->DrawLine(avg_diff, 0, avg_diff, hist_diff->GetMaximum());
  
  if (hist_diff->GetXaxis()->GetXmax() > 0 &&
      hist_diff->GetXaxis()->GetXmin() < 0)
    line_equality->DrawLine(0, 0, 0, hist_diff->GetMaximum());
  
  // Draw line for equality if it can be seen
  drawText(Form("#mu = %.4f",hist_diff->GetMean(1)), 0.19, 0.85);
  drawText(Form("#sigma = %.4f",hist_diff->GetStdDev(1)), 0.19, 0.8);
  
#ifndef paperplot
  // Draw some text giving info on the setup
  gCanvas_double->cd();
  gPad->SetRightMargin(0.05/2);
  gPad->SetLeftMargin(0.135/2);
  gPad->SetBottomMargin(0.085);
  gPad->SetTopMargin(0.075);
  drawText("#bf{ePIC} Test Stand", gPad->GetLeftMargin(), 0.965, false, kBlack, 0.03);
  drawText("#bf{Debrecen} SiPM Test Setup @ #bf{Yale}", gPad->GetLeftMargin(), 0.935, false, kBlack, 0.03);
  drawText(Form("Hamamatsu #bf{%s}", Hamamatsu_SiPM_Code), 1-gPad->GetRightMargin(), 0.965, true, kBlack, 0.03);
  drawText(Form("%s", string_tempcorr[flag_run_at_25_celcius]), 1-gPad->GetRightMargin(), 0.935, true, kBlack, 0.023);
#endif
  
  gCanvas_double->SaveAs(Form("../plots/single_plots/correlations/corrl_IV_SPS_Vbr%s_%s.pdf",
                              string_tempcorr_short[flag_run_at_25_celcius],
                              gReader->GetTrayStrings()->at(index_1).c_str()));
  
  return;
}// End of sipm_batch_summary_sheet::makeCorrelationIV



// Construct histograms of Dark Current for the trays in storage
// Accesses data via global pointers in the header file
//
// TODO return TObjectArray for summary sheet
void makeHist_DarkCurrent() {
  
  // TODO currently runs over all trays but would be good to check it for single trays
  
  gCanvas_solo->Clear();
  gCanvas_solo->SetCanvasSize(800, 600);
  gPad->SetLogy();
  gPad->SetLeftMargin(0.1);
  gPad->SetRightMargin(0.03);
  gPad->SetTicks(1,1);
  gPad->SetTopMargin(0.1);

  
  // Make histograms
  TH1D* hist_dark_current_undervoltage[2];
  hist_dark_current_undervoltage[0] = new TH1D("hist_dark_current_undervoltage_cassette",
                                               ";Dark Current I_{dark} [nA];Count of SiPMs",
                                               2*darkcurr_limits[1], darkcurr_limits[0], darkcurr_limits[1]);
  hist_dark_current_undervoltage[1] = new TH1D("hist_dark_current_undervoltage_robot",
                                               ";Dark Current I_{dark} [nA];Count of SiPMs",
                                               2*darkcurr_limits[1], darkcurr_limits[0], darkcurr_limits[1]);
  TH1D* hist_dark_current_overvoltage[2];
  hist_dark_current_overvoltage[0] = new TH1D("hist_dark_current_overvoltage_cassette",
                                              ";Dark Current I_{dark} [nA];Count of SiPMs",
                                              2*darkcurr_limits[1], darkcurr_limits[0], darkcurr_limits[1]);
  hist_dark_current_overvoltage[1] = new TH1D("hist_dark_current_overvoltage_robot",
                                              ";Dark Current I_{dark} [nA];Count of SiPMs",
                                              2*darkcurr_limits[1], darkcurr_limits[0], darkcurr_limits[1]);
  
  // Gather all tray data
  std::vector<int>* modes = gReader->GetTrayModes();
  for (int i_tray = 0; i_tray < gReader->GetTrayStrings()->size(); ++i_tray) {
    int IV_size = gReader->GetIV()->at(i_tray)->IV_Vpeak->size();
    for (int i_IV = 1; i_IV <= IV_size; ++i_IV) {
      if (modes->at(i_tray) == 0) { //cassette
        hist_dark_current_undervoltage[0]->Fill(gReader->GetIV()->at(i_tray)->Idark_3below->at(i_IV - 1));
        hist_dark_current_overvoltage[0]->Fill(gReader->GetIV()->at(i_tray)->Idark_4above->at(i_IV - 1));
      } else if (modes->at(i_tray) == 1) { // robot
        hist_dark_current_undervoltage[1]->Fill(gReader->GetIV()->at(i_tray)->Idark_3below->at(i_IV - 1));
        hist_dark_current_overvoltage[1]->Fill(gReader->GetIV()->at(i_tray)->Idark_4above->at(i_IV - 1));
      }
    }
  }
  
  // plot histograms
  hist_dark_current_undervoltage[0]->SetLineColor(color_accent2[0]);
  hist_dark_current_undervoltage[0]->SetFillColorAlpha(color_accent2[0], 0.2);
  hist_dark_current_overvoltage[0]->SetLineColor(color_accent2[1]);
  hist_dark_current_overvoltage[0]->SetFillColorAlpha(color_accent2[2], 0.2);
  hist_dark_current_undervoltage[1]->SetLineColor(color_accent1[0]);
  hist_dark_current_undervoltage[1]->SetFillColorAlpha(color_accent1[0], 0.2);
  hist_dark_current_overvoltage[1]->SetLineColor(color_accent1[1]);
  hist_dark_current_overvoltage[1]->SetFillColorAlpha(color_accent1[2], 0.2);
  
  
  double range_Idark_plot[2] = {0.5, 3.75*TMath::Max(hist_dark_current_undervoltage[0]->GetMaximum(),
                                                      hist_dark_current_undervoltage[1]->GetMaximum()) };
  hist_dark_current_undervoltage[0]->GetYaxis()->SetRangeUser(range_Idark_plot[0], range_Idark_plot[1]);
  hist_dark_current_undervoltage[0]->GetXaxis()->SetTitleOffset(1.2);
  hist_dark_current_undervoltage[1]->GetYaxis()->SetRangeUser(range_Idark_plot[0], range_Idark_plot[1]);
  hist_dark_current_undervoltage[1]->GetXaxis()->SetTitleOffset(1.2);
  
  // Draw the histograms
  if (hist_dark_current_undervoltage[0]->GetEntries() > 0 &&
      hist_dark_current_undervoltage[1]->GetEntries() > 0) {
    hist_dark_current_undervoltage[0]->Draw("hist");
    hist_dark_current_overvoltage[0]->Draw("hist same");
    hist_dark_current_undervoltage[1]->Draw("hist same");
    hist_dark_current_overvoltage[1]->Draw("hist same");
    drawText("Cassette + Robotic Setup", 1.-gPad->GetRightMargin(), 0.96, true, kBlack, 0.045);
  } else if (hist_dark_current_undervoltage[0]->GetEntries() > 0) {
    hist_dark_current_undervoltage[0]->Draw("hist");
    hist_dark_current_overvoltage[0]->Draw("hist same");
    drawText("Cassette Setup", 1.-gPad->GetRightMargin(), 0.96, true, kBlack, 0.045);
  } else if (hist_dark_current_undervoltage[1]->GetEntries() > 0) {
    hist_dark_current_undervoltage[1]->Draw("hist");
    hist_dark_current_overvoltage[1]->Draw("hist same");
    drawText("Robotic Setup", 1.-gPad->GetRightMargin(), 0.96, true, kBlack, 0.045);
  } else return;
  
  // Draw lines representing spec sheet limits
  TLine* contract_line = new TLine();
  contract_line->SetLineColor(kBlack);
  contract_line->DrawLine(Hamamatsu_spec_max_Idark, range_Idark_plot[0],
                          Hamamatsu_spec_max_Idark, range_Idark_plot[1]);
  
  float total_margin_horizontal = gPad->GetRightMargin() + gPad->GetLeftMargin();
  float specmax_position = gPad->GetLeftMargin() + (1-total_margin_horizontal)*(Hamamatsu_spec_max_Idark / darkcurr_limits[1]) + 0.005;
  drawText("Hamamatsu Spec Maximum at V_{^{op}}", specmax_position, 0.85, false, kBlack, 0.03)->SetTextAngle(270);
  
  // Legend for the two histograms
  TLegend* dark_current_legend = new TLegend(0.2, 0.68, 0.5, 0.85);
  dark_current_legend->SetLineWidth(0);
  if (hist_dark_current_undervoltage[0]->GetEntries() > 0) {
    dark_current_legend->AddEntry(hist_dark_current_undervoltage[0], "I_{dark} at V = (V_{bd} #minus 3) [cassette]", "f");
    dark_current_legend->AddEntry(hist_dark_current_overvoltage[0], "I_{dark} at V = (V_{bd} + 4) [cassette]", "f");
  } if (hist_dark_current_undervoltage[1]->GetEntries() > 0) {
    dark_current_legend->AddEntry(hist_dark_current_undervoltage[1], "I_{dark} at V = (V_{bd} #minus 3) [robot]", "f");
    dark_current_legend->AddEntry(hist_dark_current_overvoltage[1], "I_{dark} at V = (V_{bd} + 4) [robot]", "f");
  }
  dark_current_legend->Draw();
  
  // Display tray numbers according to the value in the config file
  float text_size = 0.022;
  float hamamatsu_tray_xpos = specmax_position + 0.06;
  float hamamatsu_tray_ypos = 1 - gPad->GetTopMargin() - 0.06;
  drawText(Form("Hamamatsu #bf{%s}",Hamamatsu_SiPM_Code), 0.97, hamamatsu_tray_ypos+0.075, true, kBlack, 0.035);
  int num_trays_displayed = 0;
  if (tray_display_mode == 0) {
    
  } else if (tray_display_mode == 1) {
    // Display all tray numbers
    
    drawText("Data SiPM Tray IDs:", hamamatsu_tray_xpos-0.02, hamamatsu_tray_ypos, false, kBlack, 0.034);
    for (int i_tray = 1; i_tray <= gReader->GetTrayStrings()->size(); ++i_tray) {
      if (i_tray % 2 == 0) {
        drawText(Form("%s", gReader->GetTrayStrings()->at(i_tray-1).c_str()), hamamatsu_tray_xpos + 0.14, hamamatsu_tray_ypos - text_size*std::floor((i_tray+1)/2), false, kBlack, text_size);
      } else {
        drawText(Form("%s", gReader->GetTrayStrings()->at(i_tray-1).c_str()), hamamatsu_tray_xpos, hamamatsu_tray_ypos - text_size*std::floor((i_tray+1)/2), false, kBlack, text_size);
      }
    }// End of tray drawing
    
    num_trays_displayed = gReader->GetTrayStrings()->size();
  } else if (tray_display_mode == 2) {
    // Find the tray ranges to report in a slightly more condensed fasion
    std::vector<std::string> tray_batches;
    std::vector<int> tray_batch_min;
    std::vector<int> tray_batch_max;
    std::vector<int> tray_modes;
    for (int i_tray = 0; i_tray < gReader->GetTrayStrings()->size(); ++i_tray) {
      
      // Check if this tray batch exists already
      std::string read_batch = gReader->GetTrayStrings()->at(i_tray).substr(0, 9);
      for (int i_cand = 0; i_cand < tray_batches.size(); ++i_cand) {
        if (read_batch.compare(tray_batches.at(i_cand)) == 0) {
          // Match found!
          int c_index = std::stoi(gReader->GetTrayStrings()->at(i_tray).substr(9, 11));
          if (c_index < tray_batch_min[i_cand]) tray_batch_min[i_cand] = c_index;
          if (c_index > tray_batch_max[i_cand]) tray_batch_max[i_cand] = c_index;
          
          // continue
          goto nextloop;
        }
      }// End of check
      
      // Not found--Append to list
      tray_batches.push_back(read_batch);
      tray_batch_min.push_back(std::stoi(gReader->GetTrayStrings()->at(i_tray).substr(9, 11)));
      tray_batch_max.push_back(std::stoi(gReader->GetTrayStrings()->at(i_tray).substr(9, 11)));
      tray_modes.push_back(gReader->GetTrayModes()->at(i_tray));
      
    nextloop:
      continue;
    }// End of tray data sorting/condensing
    
    // Add a note for which SiPM trays are included in the data
    
    drawText("Data SiPM Tray IDs:", hamamatsu_tray_xpos-0.02, hamamatsu_tray_ypos, false, kBlack, 0.034);
    for (int i_list = 1; i_list <= tray_batches.size(); ++i_list) {
      if (i_list % 2 == 0) {
        drawText(Form("%s{%02d-%02d}", tray_batches[i_list-1].c_str(), tray_batch_min[i_list-1],tray_batch_max[i_list-1]),
                 hamamatsu_tray_xpos + 0.14, hamamatsu_tray_ypos - text_size*std::floor((i_list+1)/2), false, plot_colors[tray_modes[i_list-1]], text_size);
      } else {
        drawText(Form("%s{%02d-%02d}", tray_batches[i_list-1].c_str(), tray_batch_min[i_list-1],tray_batch_max[i_list-1]),
                 hamamatsu_tray_xpos, hamamatsu_tray_ypos - text_size*std::floor((i_list+1)/2), false, plot_colors[tray_modes[i_list-1]], text_size);
      }
    }// End of tray drawing
    
    num_trays_displayed = tray_batches.size();
  }// End of tray display
  
  // Mark note counts over spec maxiumum
  float overint_ypos = hamamatsu_tray_ypos - text_size*std::floor((num_trays_displayed+1)/2) - 0.08*(1 + tray_display_mode == 0);
  drawText("SiPMs over spec max", hamamatsu_tray_xpos-0.02, overint_ypos, false, kBlack, 0.035);
  drawText(Form("(%.1f nA at V_{bd} + 4): ",Hamamatsu_spec_max_Idark), hamamatsu_tray_xpos-0.02, overint_ypos-0.04, false, kBlack, 0.035);
  int count_overmax = countDarkCurrentOverLimitAllTrays(Hamamatsu_spec_max_Idark);
  int count_total = countSiPMsAllTrays();
  float percent_overmax = 100. * count_overmax / count_total;
  drawText(Form("#color[2]{#bf{%i}} of %i (#color[2]{#bf{%.1f}}%%)",count_overmax, count_total, percent_overmax),
           hamamatsu_tray_xpos-0.02, overint_ypos - 0.1, false, kBlack, 0.035);
  
  
  // Draw some text giving info on the setup
  drawText("#bf{ePIC} Test Stand", 0.1, 0.957, false, kBlack, 0.04);
  drawText("#bf{Debrecen} SiPM Test Setup @ #bf{Yale}", 0.1, 0.915, false, kBlack, 0.04);
  
  //save histograms
  gCanvas_solo->SaveAs("../plots/single_plots/IV_scan/dark_current_histograms.pdf");
  
  return;
}// End of sipm_batch_summary_sheet::makeHist_DarkCurrent

//========================================================================== Solo plot generating Macros: Indexed series



// Construct a scatter plot of V_peak and V_bd vs SiPM index for each SiPM tray
// This enables one to clearly see systematic trends/compare outliers over testing time
//
// TODO return TObjectArray for summary sheet
void makeIndexSeries(bool flag_run_at_25_celcius) {
  
  // Set up canvas
  gCanvas_solo->Clear();
  gCanvas_solo->SetCanvasSize(1500, 600);
  gCanvas_solo->cd();
  gPad->SetTicks(1,1);
  gPad->SetRightMargin(0.02);
  gPad->SetLeftMargin(0.06);
  gPad->SetTopMargin(0.11);
#ifdef paperplot
  gPad->SetTopMargin(0.05);
  gPad->SetLeftMargin(0.10);
#endif
  
  // Iterate over all available data
  for (int i_tray = 0; i_tray < gReader->GetTrayStrings()->size(); ++i_tray) {
    
    int IV_size = gReader->GetIV()->at(i_tray)->IV_Vpeak->size();
    int SPS_size = gReader->GetSPS()->at(i_tray)->SPS_Vbd->size();
    if (IV_size != SPS_size) {
      std::cout << "Warning in <sipm_batch_summary_sheet::makeIndexSeries>: SPS and IV arrays for tray ";
      std::cout << gReader->GetTrayStrings()->at(i_tray) << " are of unequal size!" << std::endl;
      std::cout << "All data will be plotted and indices will be assumed regularly correlated, take caution that this is handled correctly." << std::endl;
    }
    
    // Make histograms
    TH1F* hist_indexed_Vpeak = new TH1F("hist_indexed_Vpeak", 
                                        ";SiPM index [flattened];V_{bd} [V]",
                                        IV_size, 0, IV_size);
    TH1F* hist_indexed_Vbreakdown = new TH1F("hist_indexed_Vbreakdown",
                                            ";SiPM index [flattened];V_{bd} [V]",
                                            SPS_size, 0, SPS_size);
    
    // Append all data
    if (flag_run_at_25_celcius) {
      for (int i_IV = 1; i_IV <= IV_size; ++i_IV) {
//        if (gReader->GetIV()->at(i_tray)->IV_Vpeak_25C->at(i_IV) == 0) continue;
//        hist_indexed_Vpeak->SetBinContent(i_IV, gReader->GetIV()->at(i_tray)->avg_temp->at(i_IV - 1)); // Testing temperature, delete this!!!
        hist_indexed_Vpeak->SetBinContent(i_IV, gReader->GetIV()->at(i_tray)->IV_Vpeak_25C->at(i_IV - 1));
      }
      for (int i_SPS = 1; i_SPS <= SPS_size; ++i_SPS) {
//        if (gReader->GetSPS()->at(i_tray)->SPS_Vbd_25C->at(i_SPS - 1) == 0) continue;
//        hist_indexed_Vbreakdown->SetBinContent(i_SPS, gReader->GetSPS()->at(i_tray)->avg_temp->at(i_SPS - 1)); // Testing temperature, delete this!!!
        hist_indexed_Vbreakdown->SetBinContent(i_SPS, gReader->GetSPS()->at(i_tray)->SPS_Vbd_25C->at(i_SPS - 1));
      }
    } else {
      for (int i_IV = 1; i_IV <= IV_size; ++i_IV) {
//        if (gReader->GetIV()->at(i_tray)->IV_Vpeak->at(i_IV - 1) == 0) continue;
        hist_indexed_Vpeak->SetBinContent(i_IV, gReader->GetIV()->at(i_tray)->IV_Vpeak->at(i_IV - 1));
      }
      for (int i_SPS = 1; i_SPS <= SPS_size; ++i_SPS) {
//        if (gReader->GetSPS()->at(i_tray)->SPS_Vbd->at(i_SPS - 1) == 0) continue;
        hist_indexed_Vbreakdown->SetBinContent(i_SPS, gReader->GetSPS()->at(i_tray)->SPS_Vbd->at(i_SPS - 1));
      }
    }
    
    // Gather average V_bd for the tray
    double avg_voltages[2];
    if (flag_use_all_trays_for_averages) {
      avg_voltages[0] = getAvgVpeakAllTrays(flag_run_at_25_celcius); //IV
      avg_voltages[1] = getAvgVbreakdownAllTrays(flag_run_at_25_celcius); //SPS
    } else {
      avg_voltages[0] = getAvgVpeak(i_tray, flag_run_at_25_celcius); //IV
      avg_voltages[1] = getAvgVbreakdown(i_tray, flag_run_at_25_celcius); //SPS
    }
    
    // Set plot range--dynamically based on the results of the testing
    double aspect_separation = (avg_voltages[0] - avg_voltages[1])/0.55;
#ifdef paperplot
    double voltplot_limits[2] = {
      avg_voltages[1] - 0.2 *aspect_separation,
      avg_voltages[0] + 0.35*aspect_separation
    };
#else
    double voltplot_limits[2] = {
      avg_voltages[1] - 0.2 *aspect_separation,
      avg_voltages[0] + 0.25*aspect_separation
    };
#endif
    
    //Debug
//    std::cout << "Average Vbr :: IV = " << avg_voltages[0] << ", SPS = " << avg_voltages[1] << "]." << std::endl;
//    std::cout << "Voltplot limits :: [" << voltplot_limits[0] << ',' << voltplot_limits[1] << "]." << std::endl;
    
    if (voltplot_limits[1] - voltplot_limits[0] < 0.25) {
      voltplot_limits[0] = voltplot_limits_static[0];
      voltplot_limits[1] = voltplot_limits_static[1];
    }
    
    // *-- plot histograms to represent the indexed SiPM test results
    
    // Set up the canvas/draw established hists
    gCanvas_solo->cd();
    hist_indexed_Vpeak->GetYaxis()->SetRangeUser(voltplot_limits[0], voltplot_limits[1]); // This line to comment out when swapping to temperature
    hist_indexed_Vpeak->GetYaxis()->SetTitleOffset(0.85);
    hist_indexed_Vpeak->SetMarkerColor(plot_colors[0]);
    hist_indexed_Vpeak->SetMarkerStyle(20);
#ifdef paperplot
    hist_indexed_Vpeak->GetXaxis()->SetLabelSize(0.05);
    hist_indexed_Vpeak->GetXaxis()->SetTitleSize(0.06);
    hist_indexed_Vpeak->GetYaxis()->SetLabelSize(0.05);
    hist_indexed_Vpeak->GetYaxis()->SetTitleSize(0.06);
#endif
    hist_indexed_Vpeak->Draw("hist p");
    
    hist_indexed_Vbreakdown->SetMarkerColor(plot_colors[1]);
    hist_indexed_Vbreakdown->SetMarkerStyle(21);
    
    // Draw reference averaged +/- 50 MV lines
    TLine* avg_line = new TLine();
    
    // Average line: V_peak (IV)
    avg_line->SetLineColor(kBlack);
    avg_line->DrawLine(0, avg_voltages[0], IV_size, avg_voltages[0]);
    avg_line->SetLineColor(kGray+2);
    avg_line->SetLineStyle(7);
    avg_line->DrawLine(0, avg_voltages[0]+0.05, IV_size, avg_voltages[0]+0.05);
    avg_line->DrawLine(0, avg_voltages[0]-0.05, IV_size, avg_voltages[0]-0.05);
    
    // Average line: V_breakdown (SPS)
    avg_line->SetLineStyle(1);
    avg_line->SetLineColor(kBlack);
    avg_line->DrawLine(0, avg_voltages[1], IV_size, avg_voltages[1]);
    avg_line->SetLineColor(kGray+2);
    avg_line->SetLineStyle(7);
    avg_line->DrawLine(0, avg_voltages[1]+0.05, IV_size, avg_voltages[1]+0.05);
    avg_line->DrawLine(0, avg_voltages[1]-0.05, IV_size, avg_voltages[1]-0.05);
    
    // Cassette test lines
    TLine* cassette_line = new TLine();
    cassette_line->SetLineColor(kGray+1);
    cassette_line->SetLineStyle(6);
    for (int i = 1; i <= 14; ++i) cassette_line->DrawLine(32*i, voltplot_limits[0], 32*i, voltplot_limits[1]);
    
    // assure points sit on top of lines
    hist_indexed_Vpeak->Draw("hist p same");
    hist_indexed_Vbreakdown->Draw("hist p same");
    
    // Legend for labeling the two V_breakdown measurement types
    float leg_extra_space = 0;
    if (flag_run_at_25_celcius) leg_extra_space = 0.04;
    TLegend* vbd_legend = new TLegend(0.635, 0.36 + leg_extra_space, 0.90, 0.51 + leg_extra_space);
    vbd_legend->SetLineWidth(0);
    vbd_legend->AddEntry(hist_indexed_Vpeak,       Form("IV V_{bd} #kern[0.3]{(#color[2]{%i} outliers)}",
                                                        countOutliersVpeak(i_tray, flag_run_at_25_celcius)), "p");
    vbd_legend->AddEntry(hist_indexed_Vbreakdown,  Form("SPS V_{bd} #kern[0.1]{(#color[2]{%i} outliers)}",
                                                        countOutliersVbreakdown(i_tray, flag_run_at_25_celcius)), "p");
    vbd_legend->Draw();
    
    // Legend for the lines marking tray average, test sets
    TLegend* line_legend = new TLegend(0.15, 0.315 + leg_extra_space, 0.45, 0.55 + leg_extra_space);
    line_legend->SetLineWidth(0);
    hist_indexed_Vpeak->SetLineColor(kBlack);
    if (flag_use_all_trays_for_averages) line_legend->AddEntry(hist_indexed_Vpeak, "Average over all trays", "l");
    else                                 line_legend->AddEntry(hist_indexed_Vpeak, "Average over tray", "l");
    line_legend->AddEntry(avg_line, "Average #pm 50mV", "l");
    line_legend->AddEntry(cassette_line, "Test Runs (32 SiPM per test)", "l");
    line_legend->Draw();
    
#ifndef paperplot
    // Draw some text giving info on the setup
    drawText("#bf{Debrecen} SiPM Test Setup @ #bf{Yale}", 0.06, 0.91, false, kBlack, 0.045);
    drawText("#bf{ePIC} Test Stand", 0.06, 0.955, false, kBlack, 0.045);
    drawText(Form("Hamamatsu #bf{%s} Tray #%s", Hamamatsu_SiPM_Code, gReader->GetTrayStrings()->at(i_tray).c_str()), 0.98, 0.95, true, kBlack, 0.05);
    drawText(Form("%s", string_tempcorr[flag_run_at_25_celcius]), 0.98, 0.905, true, kBlack, 0.04);
#endif
    
    //save histograms
    gCanvas_solo->SaveAs(Form("../plots/single_plots/indexed%s/%s_%s_indexed_Vbd%s.pdf",
                              string_tempcorr_short[flag_run_at_25_celcius],
                              gReader->GetTrayStrings()->at(i_tray).c_str(),
                              string_testmode[gReader->GetTrayModes()->at(i_tray)],
                              string_tempcorr_short[flag_run_at_25_celcius]));
    
    delete hist_indexed_Vpeak;
    delete hist_indexed_Vbreakdown;
  }
  
  return;
}// End of sipm_batch_summary_sheet::makeIndexSeries



// Construct a scatter plot of V_peak and V_bd vs SiPM index for each SiPM tray
// This enables one to clearly see systematic trends/compare outliers over testing time
//
// TODO return TObjectArray for summary sheet
void makeIndexDifference(bool flag_run_at_25_celcius) {
  
  // Set up canvas
  gCanvas_solo->Clear();
  gCanvas_solo->SetCanvasSize(1500, 450);
  gCanvas_solo->cd();
  gPad->SetTicks(1,1);
  gPad->SetRightMargin(0.02);
  gPad->SetLeftMargin(0.06);
  gPad->SetTopMargin(0.11);
#ifdef paperplot
  gPad->SetLeftMargin(0.10);
#endif
  
  // Iterate over all available data
  for (int i_tray = 0; i_tray < gReader->GetTrayStrings()->size(); ++i_tray) {
    
    int IV_size = gReader->GetIV()->at(i_tray)->IV_Vpeak->size();
    int SPS_size = gReader->GetSPS()->at(i_tray)->SPS_Vbd->size();
    if (IV_size != SPS_size) {
      std::cout << "Warning in <sipm_batch_summary_sheet::makeIndexDifference>: SPS and IV arrays for tray ";
      std::cout << gReader->GetTrayStrings()->at(i_tray) << " are of unequal size!" << std::endl;
      std::cout << "All data will be plotted and indices will be assumed regularly correlated, take caution that this is handled correctly." << std::endl;
    }
    
    // Make histograms
    TH1F* hist_indexed_Vdiff = new TH1F("hist_indexed_Vdiff",
                                        ";SiPM index [flattened];Difference V_{bd}^{IV} #minus V_{bd}^{SPS} [V]",
                                        IV_size, 0, IV_size);
    
    // Append all data
    if (flag_run_at_25_celcius) {
      for (int i_IV = 1; i_IV <= IV_size; ++i_IV) {
        hist_indexed_Vdiff->SetBinContent(i_IV,
                                          std::fabs(gReader->GetIV()->at(i_tray)->IV_Vpeak_25C->at(i_IV - 1) -
                                                    gReader->GetSPS()->at(i_tray)->SPS_Vbd_25C->at(i_IV - 1) ) );
      }
    } else {
      for (int i_IV = 1; i_IV <= IV_size; ++i_IV) {
        hist_indexed_Vdiff->SetBinContent(i_IV,
                                          std::fabs(gReader->GetIV()->at(i_tray)->IV_Vpeak->at(i_IV - 1) -
                                                    gReader->GetSPS()->at(i_tray)->SPS_Vbd->at(i_IV - 1) ) );
      }
    }// End of bin content setting
    
    // Gather average V_bd for the tray
    double avg_diff;
    if (flag_use_all_trays_for_averages) {
      avg_diff = std::fabs(getAvgVpeakAllTrays(flag_run_at_25_celcius) -
                           getAvgVbreakdownAllTrays(flag_run_at_25_celcius) );
    } else {
      avg_diff = std::fabs(getAvgVpeak(i_tray, flag_run_at_25_celcius) -
                           getAvgVbreakdown(i_tray, flag_run_at_25_celcius) ); //SPS
    }
    
    // Set plot to be used in displaying the data
    double voltplot_limits[2] = {0.45, 0.625};
    if (gReader->GetTrayModes()->at(i_tray) == 1) {
      voltplot_limits[0] = 0.57;
      voltplot_limits[1] = 0.71;
    }
    
    // *-- plot histograms to represent the indexed SiPM test results
    
    // Set up the canvas/draw established hists
    gCanvas_solo->cd();
    hist_indexed_Vdiff->GetYaxis()->SetRangeUser(voltplot_limits[0], voltplot_limits[1]);
    hist_indexed_Vdiff->GetYaxis()->SetTitleOffset(0.85);
    hist_indexed_Vdiff->SetMarkerColor(plot_colors[2]);
    hist_indexed_Vdiff->SetMarkerStyle(20);
#ifdef paperplot
    hist_indexed_Vdiff->GetXaxis()->SetLabelSize(0.07);
    hist_indexed_Vdiff->GetXaxis()->SetTitleSize(0.08);
    hist_indexed_Vdiff->GetXaxis()->SetTitleOffset(0.5);
    hist_indexed_Vdiff->GetYaxis()->SetLabelSize(0.07);
    hist_indexed_Vdiff->GetYaxis()->SetTitleSize(0.08);
    hist_indexed_Vdiff->GetYaxis()->SetTitleOffset(0.5);
#endif
    hist_indexed_Vdiff->Draw("hist p");
    
    
    // Draw reference averaged difference
    TLine* avg_line = new TLine();
    
    // Average difference line
    avg_line->SetLineColor(kBlack);
    avg_line->DrawLine(0, avg_diff, IV_size, avg_diff);
    
    // Cassette test lines
    TLine* cassette_line = new TLine();
    cassette_line->SetLineColor(kGray+1);
    cassette_line->SetLineStyle(6);
    for (int i = 1; i <= 14; ++i) cassette_line->DrawLine(32*i, voltplot_limits[0], 32*i, voltplot_limits[1]);
    
    // assure points sit on top of lines
    hist_indexed_Vdiff->Draw("hist p same");
    
    // Legend for labeling the two V_breakdown measurement types
//    TLegend* vbd_legend = new TLegend(0.635, 0.15, 0.90, 0.35);
//    vbd_legend->SetLineWidth(0);
//    vbd_legend->AddEntry(hist_indexed_Vdiff, "Difference V_{bd}^{IV} #minus V_{bd}^{SPS}", "p");
//    vbd_legend->Draw();
    
    // Legend for the lines marking tray average, test sets
    TLegend* line_legend = new TLegend(0.15, 0.15, 0.45, 0.35);
    line_legend->SetLineWidth(0);
    hist_indexed_Vdiff->SetLineColor(kBlack);
//    line_legend->AddEntry(hist_indexed_Vdiff, "Difference V_{bd}^{IV} #minus V_{bd}^{SPS}", "p");
    if (flag_use_all_trays_for_averages) line_legend->AddEntry(hist_indexed_Vdiff, Form("Average over all trays (#color[2]{%.3f} V)",avg_diff), "l");
    else                                 line_legend->AddEntry(hist_indexed_Vdiff, Form("Average over tray (#color[2]{%.3f} V)",avg_diff), "l");
    line_legend->AddEntry(cassette_line, "Test Runs (32 SiPM per test)", "l");
    line_legend->Draw();
    
    
#ifndef paperplot
    // Draw some text giving info on the setup
    drawText("#bf{Debrecen} SiPM Test Setup @ #bf{Yale}", 0.06, 0.91, false, kBlack, 0.045);
    drawText("#bf{ePIC} Test Stand", 0.06, 0.955, false, kBlack, 0.045);
    drawText(Form("Hamamatsu #bf{%s} Tray #%s", Hamamatsu_SiPM_Code, gReader->GetTrayStrings()->at(i_tray).c_str()), 0.98, 0.95, true, kBlack, 0.05);
    drawText(Form("%s", string_tempcorr[flag_run_at_25_celcius]), 0.98, 0.905, true, kBlack, 0.04);
#endif
    
    //save histograms
    if (gReader->GetTrayModes()->at(i_tray) == 0) {// cassette
      gCanvas_solo->SaveAs(Form("../plots/single_plots/indexed_diff%s/%s_indexed_cass_diff_Vbd%s.pdf",
                                string_tempcorr_short[flag_run_at_25_celcius],
                                gReader->GetTrayStrings()->at(i_tray).c_str(),
                                string_tempcorr_short[flag_run_at_25_celcius]));
    } else {// Robot
      gCanvas_solo->SaveAs(Form("../plots/single_plots/indexed_diff%s/%s_indexed_robot_diff_Vbd%s.pdf",
                                string_tempcorr_short[flag_run_at_25_celcius],
                                gReader->GetTrayStrings()->at(i_tray).c_str(),
                                string_tempcorr_short[flag_run_at_25_celcius]));
    }// End of plot write
    
    delete hist_indexed_Vdiff;
  }// End of loop on trays
  
  return;
}// End of sipm_batch_summary_sheet::makeIndexDifference



// Construct a scatter plot of the real time temperature vs SiPM index for each SiPM tray
// This is to check temperature uniformity
void makeIndexTemperature(bool include_error_bands) {
  
  // Set up canvas
  gCanvas_solo->Clear();
  gCanvas_solo->SetCanvasSize(1000, 600);
  gCanvas_solo->cd();
  gPad->SetTicks(1,1);
  gPad->SetRightMargin(0.02);
  gPad->SetLeftMargin(0.08);
  gPad->SetTopMargin(0.11);
  
  // Iterate over all available data
  for (int i_tray = 0; i_tray < gReader->GetTrayStrings()->size(); ++i_tray) {
    
    int IV_size = gReader->GetIV()->at(i_tray)->IV_Vpeak->size();
    int SPS_size = gReader->GetSPS()->at(i_tray)->SPS_Vbd->size();
    if (IV_size != SPS_size) {
      std::cout << "Warning in <sipm_batch_summary_sheet::makeIndexTemperature>: SPS and IV arrays for tray ";
      std::cout << gReader->GetTrayStrings()->at(i_tray) << " are of unequal size!" << std::endl;
      std::cout << "All data will be plotted and indices will be assumed regularly correlated, take caution that this is handled correctly." << std::endl;
    }
    
    // Make histograms
    TH1F* hist_indexed_temp_IV = new TH1F("hist_indexed_temp_IV",
                                          ";SiPM index [flattened];Temperature [^{o}C]",
                                          IV_size, 0, IV_size);
    TH1F* hist_indexed_temp_SPS = new TH1F("hist_indexed_temp_SPS",
                                           ";SiPM index [flattened];Temperature [^{o}C]",
                                           SPS_size, 0, SPS_size);
    
    // Append all data
    double temp_average[2] = {0};
    int n_valid[2] = {0};
    // IV
    for (int i_IV = 1; i_IV <= IV_size; ++i_IV) {
      if (gReader->GetIV()->at(i_tray)->avg_temp->at(i_IV - 1) < 0) continue;
      
      ++n_valid[0];
      temp_average[0] += gReader->GetIV()->at(i_tray)->avg_temp->at(i_IV - 1);
      hist_indexed_temp_IV->SetBinContent(i_IV, gReader->GetIV()->at(i_tray)->avg_temp->at(i_IV - 1));
      hist_indexed_temp_IV->SetBinError(i_IV, gReader->GetIV()->at(i_tray)->stdev_temp->at(i_IV - 1));
    }temp_average[0] /= n_valid[0];
    
    for (int i_SPS = 1; i_SPS <= SPS_size; ++i_SPS) {
      if (gReader->GetSPS()->at(i_tray)->avg_temp->at(i_SPS - 1) < 0) continue;
      
      ++n_valid[1];
      temp_average[1] += gReader->GetSPS()->at(i_tray)->avg_temp->at(i_SPS - 1);
      hist_indexed_temp_SPS->SetBinContent(i_SPS, gReader->GetSPS()->at(i_tray)->avg_temp->at(i_SPS - 1));
      hist_indexed_temp_SPS->SetBinError(i_SPS, gReader->GetSPS()->at(i_tray)->stdev_temp->at(i_SPS - 1));
    }temp_average[1] /= n_valid[1];
    
    
    // Set plot range--dynamically based on the results of the testing
    double aspect_center = (temp_average[0] + temp_average[1])/2;
    double tempplot_limits[2] = {
      aspect_center - 2 + 1.5 * gReader->GetTrayModes()->at(i_tray),
      aspect_center + 2 - 1.5 * gReader->GetTrayModes()->at(i_tray)
    };
    
    
    
    // *-- plot histograms to represent the indexed SiPM test results
    
    // Set up the canvas/draw established hists
    gCanvas_solo->cd();
    hist_indexed_temp_IV->GetYaxis()->SetRangeUser(tempplot_limits[0], tempplot_limits[1]); // This line to comment out when swapping to temperature
    hist_indexed_temp_IV->GetYaxis()->SetTitleOffset(1.15);
    hist_indexed_temp_IV->SetMarkerColor(plot_colors[0]);
    hist_indexed_temp_IV->SetMarkerStyle(20);
    hist_indexed_temp_IV->Draw("hist p");
    
    hist_indexed_temp_SPS->SetMarkerColor(plot_colors[1]);
    hist_indexed_temp_SPS->SetMarkerStyle(21);
    
    // Draw reference averaged +/- 50 MV lines
    TLine* avg_line = new TLine();
    
//    // Average line: V_peak (IV)
//    avg_line->SetLineColor(kBlack);
//    avg_line->DrawLine(0, temp_average[0], IV_size, temp_average[0]);
//    avg_line->SetLineColor(kGray+2);
//    avg_line->SetLineStyle(7);
//    avg_line->DrawLine(0, temp_average[0]+0.05, IV_size, temp_average[0]+0.05);
//    avg_line->DrawLine(0, temp_average[0]-0.05, IV_size, temp_average[0]-0.05);
//    
//    // Average line: V_breakdown (SPS)
//    avg_line->SetLineStyle(1);
//    avg_line->SetLineColor(kBlack);
//    avg_line->DrawLine(0, temp_average[1], IV_size, temp_average[1]);
//    avg_line->SetLineColor(kGray+2);
//    avg_line->SetLineStyle(7);
//    avg_line->DrawLine(0, temp_average[1]+0.05, IV_size, temp_average[1]+0.05);
//    avg_line->DrawLine(0, temp_average[1]-0.05, IV_size, temp_average[1]-0.05);
    
    if (gReader->GetTrayModes()->at(i_tray) == 0) {
      // Cassette test lines
      TLine* cassette_line = new TLine();
      cassette_line->SetLineColor(kGray+1);
      cassette_line->SetLineStyle(6);
      for (int i = 1; i <= 14; ++i) cassette_line->DrawLine(32*i, tempplot_limits[0], 32*i, tempplot_limits[1]);
    }
    
    // assure points sit on top of lines
    hist_indexed_temp_IV->Draw("hist p same");
    hist_indexed_temp_SPS->Draw("hist p same");
    
    // Legend for labeling the two V_breakdown measurement types
    float leg_extra_space = -0.2;
    TLegend* vbd_legend = new TLegend(0.635, 0.36 + leg_extra_space, 0.90, 0.55 + leg_extra_space);
    vbd_legend->SetLineWidth(0);
    vbd_legend->SetTextSize(0.05);
    vbd_legend->AddEntry(hist_indexed_temp_IV,  "IV Temperature",  "p e1");
    vbd_legend->AddEntry(hist_indexed_temp_SPS, "SPS Temperature", "p e1");
    vbd_legend->Draw();
    
    // Legend for the lines marking tray average, test sets
//    TLegend* line_legend = new TLegend(0.15, 0.315 + leg_extra_space, 0.45, 0.55 + leg_extra_space);
//    line_legend->SetLineWidth(0);
//    hist_indexed_temp_IV->SetLineColor(kBlack);
//    if (flag_use_all_trays_for_averages) line_legend->AddEntry(hist_indexed_temp_IV, "Average over all trays", "l");
//    else                                 line_legend->AddEntry(hist_indexed_temp_IV, "Average over tray", "l");
//    line_legend->AddEntry(avg_line, "Average #pm 50mV", "l");
//    line_legend->AddEntry(cassette_line, "Test Runs (32 SiPM per test)", "l");
//    line_legend->Draw();
    
    
    // Draw some text giving info on the setup
    char string_setupmode_long[2][20] = {"Cassette", "Robotic"};
    drawText("#bf{Debrecen} SiPM Test Setup @ #bf{Yale}", gPad->GetLeftMargin(), 0.91, false, kBlack, 0.04);
    drawText("#bf{ePIC} Test Stand", gPad->GetLeftMargin(), 0.955, false, kBlack, 0.04);
    drawText(Form("Hamamatsu #bf{%s} Tray #%s", Hamamatsu_SiPM_Code, gReader->GetTrayStrings()->at(i_tray).c_str()), 0.98, 0.95, true, kBlack, 0.045);
    drawText(Form("SiPMs Measured with #color[2]{%s} Test Stand", string_setupmode_long[gReader->GetTrayModes()->at(i_tray)]), 0.98, 0.905, true, kBlack, 0.035);
    
    
    //save histograms
    char string_errors[2][10] = {"noerr","error"};
    gCanvas_solo->SaveAs(Form("../plots/single_plots/indexed_temp/%s_%s_indexed_%s.pdf",
                              gReader->GetTrayStrings()->at(i_tray).c_str(),
                              string_testmode[gReader->GetTrayModes()->at(i_tray)],
                              string_errors[include_error_bands]));
    
    delete hist_indexed_temp_IV;
    delete hist_indexed_temp_SPS;
  }
  
  return;
}// End of sipm_batch_summary_sheet::makeIndexTemperature



//========================================================================== Tray indexed plot macros (for all data with each point as a tray avg)

// Make brief indexed tray V_breakdown measurement summary
// This will show the average V_brakdown from IV and SPS measurements
// From each tray with errors representing the spread of data for each tray
//
// TODO return TObjectArray for summary sheet
void makeIndexedTray(bool flag_run_at_25_celcius,
                     bool draw_legends) {
  const bool debug_tray_index = false;
  const int n_trays = gReader->GetIV()->size();
  const int lim_trays = 8; // threshold below which to reformat the plot for few trays
  
  // Set up canvas dynamically based on the number of trays
  gCanvas_double->cd();
  gCanvas_double->Clear();
  gCanvas_double->SetCanvasSize(300+50*n_trays, 750);
  cpads.clear();
  cpads.push_back(std::vector<TPad*>());
#ifdef paperplot
  cpads[0].push_back(buildPad("index_tray_0", 0, 0.6, 1, 1));
  cpads[0].push_back(buildPad("index_tray_1", 0, 0, 1, 0.6));
#else
  cpads[0].push_back(buildPad("index_tray_0", 0, 1./3, 1, 1));
  cpads[0].push_back(buildPad("index_tray_1", 0, 0, 1, 1./3));
#endif
  
  // Set up main pad: 300+50*n x 500
  cpads[0][0]->cd();
  const float aspect_ratio = static_cast<float>(300+50*n_trays)/500.;
  gPad->SetTicks(1,1);
  gPad->SetRightMargin((0.00646*n_trays - 0.0248)*TMath::Exp(-0.0633*n_trays));
  gPad->SetLeftMargin(0.03 + 0.0859*TMath::Exp(-0.0819*n_trays));
  gPad->SetTopMargin(0.11);
  gPad->SetBottomMargin(0.005);
  double plot_window_size_x = 1.0 - gPad->GetRightMargin() - gPad->GetLeftMargin();
  
  // Set up secondary pad: 300+40*n x 250
  cpads[0][1]->cd();
  gPad->SetTicks(1,1);
  gPad->SetRightMargin(cpads[0][0]->GetRightMargin());
  gPad->SetLeftMargin(cpads[0][0]->GetLeftMargin());
  gPad->SetTopMargin(0.01);
  if (n_trays > lim_trays) gPad->SetBottomMargin(2*0.11);
  else                     gPad->SetBottomMargin(2*0.09);

  // Initialize Histograms
  // Main histograms of IV, SPS and Hamamatsu nominal
  TH1F* hist_indexed_Vpeak_tray = new TH1F("hist_indexed_Vpeak_tray",
                                           ";Hamamatsu Tray Number;V_{bd} [V]",
                                           n_trays, 0, n_trays);
  TH1F* hist_indexed_Vbreakdown_tray = new TH1F("hist_indexed_Vbreakdown",
                                                ";Hamamatsu Tray Number;V_{bd} [V]",
                                                n_trays, 0, n_trays);
  TH1F* hist_indexed_Vbreakdown_nominal = new TH1F("hist_indexed_Vbreakdown_nominal",
                                                   ";Hamamatsu Tray Number;V_{bd} [V]",
                                                   n_trays, 0, n_trays);
  // Difference against nominal for lower plot panel
  TH1F* hist_diffnominal_Vpeak = new TH1F("hist_diffnominal_Vpeak",
                                           ";Hamamatsu Tray Number;V_{bd} #minus V_{bd, Nominal} [V]",
                                           n_trays, 0, n_trays);
  TH1F* hist_diffnominal_Vbreakdown = new TH1F("hist_diffnominal_Vbreakdown",
                                                ";Hamamatsu Tray Number;V_{bd} #minus V_{bd, Nominal} [V]",
                                                n_trays, 0, n_trays);
  // Projections for computing statistical information
  TH1F* proj_diffnominal_Vpeak = new TH1F("proj_diffnominal_Vpeak",
                                          ";V_{bd} #minus V_{bd, Nominal} [V];Counts",
                                          50, -1, 1);
  TH1F* proj_diffnominal_Vbreakdown = new TH1F("proj_diffnominal_Vbreakdown",
                                               ";V_{bd} #minus V_{bd, Nominal} [V];Counts",
                                               50, -1, 1);
  
  // Alphabetize, separate by batch
  if (debug_tray_index) std::cout << "Sorted list : " << std::endl;
  int tray_reshuffle_index[n_trays];
  for (int i = 0; i < n_trays; ++i) tray_reshuffle_index[i] = i;
  std::string ref_string;
  for (int i_tray = 0; i_tray < n_trays; ++i_tray) {
    ref_string = gReader->GetTrayStrings()->at(tray_reshuffle_index[i_tray]);
    for (int j_tray = i_tray + 1; j_tray < n_trays; ++j_tray) {
      if (ref_string.compare(gReader->GetTrayStrings()->at(tray_reshuffle_index[j_tray])) > 0) {
        ref_string = gReader->GetTrayStrings()->at(tray_reshuffle_index[j_tray]);
        
        // index swap necessary to ensure that the same tray isn't repeated
        int temp = tray_reshuffle_index[i_tray];
        tray_reshuffle_index[i_tray] = tray_reshuffle_index[j_tray];
        tray_reshuffle_index[j_tray] = temp;
      }
    }// End of next element finding
    
    // Assign to reshuffled list
    if (debug_tray_index) std::cout << gReader->GetTrayStrings()->at(tray_reshuffle_index[i_tray]) << std::endl;
    ref_string = gReader->GetTrayStrings()->at(tray_reshuffle_index[i_tray]);
  }// End of alphabetize/tray sort
  
  // Gather avg data for tray measurements and add to histogram
  for (int i_tray = 0; i_tray < n_trays; ++i_tray) {
    int i_fill = tray_reshuffle_index[i_tray];
#ifdef paperplot
    char label[10];
    snprintf(label, 10, "%i", i_tray + 1);
    hist_indexed_Vpeak_tray->GetXaxis()->SetBinLabel(i_tray + 1, label);
    hist_diffnominal_Vpeak->GetXaxis()->SetBinLabel(i_tray + 1, label);
#else
    hist_indexed_Vpeak_tray->GetXaxis()->SetBinLabel(i_tray + 1, gReader->GetTrayStrings()->at(i_fill).c_str());
    hist_diffnominal_Vpeak->GetXaxis()->SetBinLabel(i_tray + 1, gReader->GetTrayStrings()->at(i_fill).c_str());
#endif
    
    hist_indexed_Vpeak_tray->SetBinContent(i_tray + 1, getAvgVpeak(i_fill, flag_run_at_25_celcius));
    hist_indexed_Vpeak_tray->SetBinError(i_tray + 1, getStdevVpeak(i_fill, flag_run_at_25_celcius));

  }// End of hist filling
  
  // Gather nominal data reported by Hamamatsu, stored in separate file
  std::ifstream nominal_file("../tray_nominal_data.txt");
  std::string line;
  while (getline(nominal_file, line)) {
    std::stringstream linestream(line);
    std::string entry;
    std::string reldata[2] = {"",""};
    while (getline(linestream, entry, ' ')) {
      if (entry.size() == 0) continue; // Repeated spaces
      if (entry[0] == '#') continue; // Comments
      
      // Gather relevant data
      if (reldata[0].compare("") == 0) reldata[0] = entry;
      else if (reldata[1].compare("") == 0) reldata[1] = entry;
      else break;
    }
    
    // search for matching trays among the gathered data
    for (int i_tray = 0; i_tray < n_trays; ++i_tray) {
      int i_fill = tray_reshuffle_index[i_tray];
      if (reldata[0].compare(gReader->GetTrayStrings()->at(i_fill)) == 0) {
        if (debug_tray_index) {
          std::cout << "Matching nominal found on tray " << t_blu << reldata[0] << t_def << " :: ";
          std::cout << t_red << std::stof(reldata[1]) << t_def << std::endl;
        }
        
        hist_indexed_Vbreakdown_nominal->SetBinContent(i_tray + 1, std::stof(reldata[1]) - 4.0);
        hist_indexed_Vbreakdown_nominal->SetBinError(i_tray + 1, 0);
        
        // Set hists for difference against the nominal
        hist_diffnominal_Vpeak->SetBinContent(i_tray + 1,       hist_indexed_Vpeak_tray->GetBinContent(i_tray + 1) - std::stof(reldata[1]) + 4.0);
        hist_diffnominal_Vpeak->SetBinError(i_tray + 1,         hist_indexed_Vpeak_tray->GetBinError(i_tray + 1));
        hist_diffnominal_Vbreakdown->SetBinContent(i_tray + 1,  hist_indexed_Vbreakdown_tray->GetBinContent(i_tray + 1) - std::stof(reldata[1]) + 4.0);
        hist_diffnominal_Vbreakdown->SetBinError(i_tray + 1,    hist_indexed_Vbreakdown_tray->GetBinError(i_tray + 1));
        
        // Projection histograms
        hist_indexed_Vbreakdown_tray->SetBinContent(i_tray + 1, getAvgVbreakdown(i_fill, flag_run_at_25_celcius));
        hist_indexed_Vbreakdown_tray->SetBinError(i_tray + 1, getStdevVbreakdown(i_fill, flag_run_at_25_celcius));
        
        proj_diffnominal_Vpeak->Fill(hist_indexed_Vpeak_tray->GetBinContent(i_tray + 1) - std::stof(reldata[1]) + 4.0);
        proj_diffnominal_Vbreakdown->Fill(hist_indexed_Vbreakdown_tray->GetBinContent(i_tray + 1) - std::stof(reldata[1]) + 4.0);
      }
    }// End of data matching
  }// End of nominal data gathering
  
  // Format histograms
  cpads[0][0]->cd();
  double title_scale = 0.919 - 0.0115*n_trays;
  if (n_trays > lim_trays) hist_indexed_Vpeak_tray->GetXaxis()->SetTitleOffset(1.40);
  hist_indexed_Vpeak_tray->GetYaxis()->SetRangeUser(voltplot_limits_static[0], voltplot_limits_static[1]);
  hist_indexed_Vpeak_tray->GetYaxis()->SetTitleOffset(title_scale*(0.6 + 0.8/aspect_ratio));
  hist_indexed_Vpeak_tray->GetYaxis()->SetTickLength(plot_window_size_x * 0.5/n_trays);
  hist_indexed_Vpeak_tray->SetLineColor(plot_colors[0]);
  hist_indexed_Vpeak_tray->SetLineWidth(2);
  hist_indexed_Vpeak_tray->SetFillColorAlpha(plot_colors[0],0);
  hist_indexed_Vpeak_tray->SetMarkerColor(plot_colors[0]);
  hist_indexed_Vpeak_tray->SetMarkerStyle(20);
  hist_indexed_Vpeak_tray->SetMarkerSize(1.0 + 1.0/aspect_ratio);
  hist_indexed_Vpeak_tray->Draw("b p e1 x0");
  
  hist_indexed_Vbreakdown_tray->SetLineColor(plot_colors[1]);
  hist_indexed_Vbreakdown_tray->SetLineWidth(2);
  hist_indexed_Vbreakdown_tray->SetFillColorAlpha(plot_colors[1],0);
  hist_indexed_Vbreakdown_tray->SetMarkerColor(plot_colors[1]);
  hist_indexed_Vbreakdown_tray->SetMarkerStyle(21);
  hist_indexed_Vbreakdown_tray->SetMarkerSize(1.0 + 1.0/aspect_ratio);
  
  hist_indexed_Vbreakdown_nominal->SetLineColor(kBlack);
  hist_indexed_Vbreakdown_nominal->SetLineWidth(2);
  hist_indexed_Vbreakdown_nominal->SetFillColorAlpha(kBlack,0);
  hist_indexed_Vbreakdown_nominal->SetMarkerColor(kBlack);
  hist_indexed_Vbreakdown_nominal->SetMarkerStyle(53);
  hist_indexed_Vbreakdown_nominal->SetMarkerSize(1.0 + 1.0/aspect_ratio);
  
  cpads[0][1]->cd();
  if (n_trays > lim_trays) hist_diffnominal_Vpeak->GetXaxis()->SetTitleOffset(1.40);
#ifdef paperplot
  hist_diffnominal_Vpeak->GetYaxis()->SetRangeUser(diffplot_limits_static[0] - 0.15, diffplot_limits_static[1] + 0.15);
  hist_diffnominal_Vpeak->GetXaxis()->SetTitleSize(3.0 * hist_diffnominal_Vpeak->GetXaxis()->GetTitleSize());
  hist_diffnominal_Vpeak->GetXaxis()->SetLabelSize(3.0 * hist_diffnominal_Vpeak->GetXaxis()->GetLabelSize());
  hist_diffnominal_Vpeak->GetYaxis()->SetLabelSize(3.0 * hist_diffnominal_Vpeak->GetYaxis()->GetLabelSize());
  hist_diffnominal_Vpeak->GetYaxis()->SetTitleSize(3.0 * hist_diffnominal_Vpeak->GetYaxis()->GetTitleSize());
#else
  hist_diffnominal_Vpeak->GetYaxis()->SetRangeUser(diffplot_limits_static[0], diffplot_limits_static[1]);
  hist_diffnominal_Vpeak->GetXaxis()->SetTitleSize(2.0 * hist_diffnominal_Vpeak->GetXaxis()->GetTitleSize());
  hist_diffnominal_Vpeak->GetXaxis()->SetLabelSize(2.0 * hist_diffnominal_Vpeak->GetXaxis()->GetLabelSize());
  hist_diffnominal_Vpeak->GetYaxis()->SetLabelSize(2.0 * hist_diffnominal_Vpeak->GetYaxis()->GetLabelSize());
  hist_diffnominal_Vpeak->GetYaxis()->SetTitleSize(2.0 * hist_diffnominal_Vpeak->GetYaxis()->GetTitleSize());
#endif
  hist_diffnominal_Vpeak->GetXaxis()->SetTickSize(2.0 * hist_diffnominal_Vpeak->GetXaxis()->GetTickLength());
  hist_diffnominal_Vpeak->GetXaxis()->SetLabelOffset(2.0 * hist_diffnominal_Vpeak->GetXaxis()->GetLabelOffset());
  hist_diffnominal_Vpeak->GetYaxis()->SetNdivisions(505);
  hist_diffnominal_Vpeak->GetYaxis()->SetTitleOffset(title_scale*0.5*(0.6 + 0.8/aspect_ratio));
  hist_diffnominal_Vpeak->GetYaxis()->SetTickLength(plot_window_size_x * 0.5/n_trays);
  hist_diffnominal_Vpeak->SetLineColor(plot_colors[0]);
  hist_diffnominal_Vpeak->SetLineWidth(hist_indexed_Vpeak_tray->GetLineWidth());
  hist_diffnominal_Vpeak->SetFillColorAlpha(plot_colors[0], 0);
  hist_diffnominal_Vpeak->SetMarkerColor(plot_colors[0]);
  hist_diffnominal_Vpeak->SetMarkerStyle(hist_indexed_Vpeak_tray->GetMarkerStyle());
  hist_diffnominal_Vpeak->SetMarkerSize(hist_indexed_Vpeak_tray->GetMarkerSize());
  hist_diffnominal_Vpeak->SetTickLength(0.04);
  hist_diffnominal_Vpeak->Draw("b p e1 x0");
  
  hist_diffnominal_Vbreakdown->SetLineColor(plot_colors[1]);
  hist_diffnominal_Vbreakdown->SetLineWidth(hist_indexed_Vbreakdown_tray->GetLineWidth());
  hist_diffnominal_Vbreakdown->SetFillColorAlpha(plot_colors[1], 0);
  hist_diffnominal_Vbreakdown->SetMarkerColor(plot_colors[1]);
  hist_diffnominal_Vbreakdown->SetMarkerStyle(hist_indexed_Vbreakdown_tray->GetMarkerStyle());
  hist_diffnominal_Vbreakdown->SetMarkerSize(hist_indexed_Vbreakdown_tray->GetMarkerSize());
  
  // Draw reference averaged +/- 50 MV lines, average over all trays
  double avg_voltages[2];
  avg_voltages[0] = getAvgVpeakAllTrays(flag_run_at_25_celcius); //IV
  avg_voltages[1] = getAvgVbreakdownAllTrays(flag_run_at_25_celcius); //SPS
  
  // TObjects for drawing
  TLine* avg_line = new TLine();
  TLine* dev_line = new TLine();
  
  // Unity line for deviation plot
  cpads[0][1]->cd();
  dev_line->SetLineColor(kGray + 1);
  dev_line->DrawLine(0, 0, n_trays, 0);
  
  // Average line: V_peak (IV)
  cpads[0][0]->cd();
  avg_line->SetLineColor(kBlack);
  avg_line->DrawLine(0, avg_voltages[0], n_trays, avg_voltages[0]);
  dev_line->SetLineColor(kGray+2);
  dev_line->SetLineStyle(7);
  dev_line->DrawLine(0, avg_voltages[0]+0.05, n_trays, avg_voltages[0]+0.05);
  dev_line->DrawLine(0, avg_voltages[0]-0.05, n_trays, avg_voltages[0]-0.05);
  
  // Average line: V_breakdown (SPS)
  avg_line->DrawLine(0, avg_voltages[1], n_trays, avg_voltages[1]);
  dev_line->DrawLine(0, avg_voltages[1]+0.05, n_trays, avg_voltages[1]+0.05);
  dev_line->DrawLine(0, avg_voltages[1]-0.05, n_trays, avg_voltages[1]-0.05);
  
  
  
  // SiPM batch delimeter lines, dynamic to the input data
  TLine* batch_line = new TLine();
  batch_line->SetLineColor(kGray+1);
  batch_line->SetLineStyle(6);
  std::string last_batch;
  float start_of_batch = 0.5;
  for (int i_tray = 0; i_tray < n_trays; ++i_tray) {
    std::stringstream traystream(gReader->GetTrayStrings()->at(tray_reshuffle_index[i_tray]));
    if (i_tray == 0) {getline(traystream, last_batch, '-'); continue;}
    
    std::string next_batch;
    getline(traystream, next_batch, '-');
    if (last_batch.compare(next_batch) != 0 || i_tray == n_trays - 1) {
      // draw new batch delimiter
      if (last_batch.compare(next_batch) != 0) {
        cpads[0][1]->cd();
        batch_line->DrawLine(i_tray, diffplot_limits_static[0], i_tray, diffplot_limits_static[1]);
        cpads[0][0]->cd();
        batch_line->DrawLine(i_tray, voltplot_limits_static[0], i_tray, voltplot_limits_static[1]);
      }
      
      // Label the batch on the plot
      double batch_text_x = gPad->GetLeftMargin() + plot_window_size_x * static_cast<float>(start_of_batch)/n_trays + 0.01;
      drawText(Form("Batch %s", last_batch.c_str()), batch_text_x, 0.81, false, kBlack, 0.0375);
      if (last_batch.compare("250717") == 0) drawText("(ORNL)", batch_text_x, 0.77, false, kBlack, 0.0375);
      
      // continue to next batch
      last_batch = next_batch;
      start_of_batch = i_tray;
    }
  }// End of batch delimiter lines
  
  
  
  // assure points sit on top of lines
  cpads[0][0]->cd();
  hist_indexed_Vpeak_tray->Draw("b p e1 x0 same");
  hist_indexed_Vbreakdown_tray->Draw("b p e1 x0 same");
  hist_indexed_Vbreakdown_nominal->Draw("b p e1 x0 same");
  
  // Legend for labeling the two V_breakdown measurement types
  double first_x_margin = gPad->GetLeftMargin() + plot_window_size_x * 5.0/n_trays;
  if (draw_legends) {
    double base_legend_margin_ticks = gPad->GetLeftMargin() + plot_window_size_x * 0.5/n_trays;
    TLegend* vbd_legend = new TLegend(base_legend_margin_ticks, 0.05, first_x_margin - 0.02, 0.27);
    vbd_legend->SetLineWidth(0);
    vbd_legend->AddEntry(hist_indexed_Vbreakdown_nominal, "Hamamatsu Nominal", "p");
    vbd_legend->AddEntry(hist_indexed_Vpeak_tray, "IV V_{bd} (also called V_{peak})", "p");
    vbd_legend->AddEntry(hist_indexed_Vbreakdown_tray, "SPS V_{bd}", "p");
    vbd_legend->Draw();
  }// End of legend drawing
  
  
  // Draw some text giving info on the setup
  double right_text_margin = gPad->GetRightMargin() - (n_trays <= lim_trays)*0.01;
  double left_text_margin = gPad->GetLeftMargin() - (n_trays <= lim_trays)*0.05;
  drawText("#bf{Debrecen} SiPM Test Setup @ #bf{Yale}",           left_text_margin, 0.91, false, kBlack, 0.04);
  drawText("#bf{ePIC} Test Stand",                                left_text_margin, 0.955, false, kBlack, 0.045);
  drawText(Form("Hamamatsu #bf{%s}", Hamamatsu_SiPM_Code),        1.0-right_text_margin, 0.95, true, kBlack, 0.045);
  drawText(Form("%s", string_tempcorr[flag_run_at_25_celcius]),   1.0-right_text_margin, 0.905, true, kBlack, 0.035);
  
  
  // Legend for the lines marking tray average, test sets
  if (draw_legends) {
    TLegend* line_legend = new TLegend(first_x_margin + 0.005, 0.05, first_x_margin + plot_window_size_x * 5.0/n_trays - 0.01, 0.27);
    line_legend->SetLineWidth(0);
    line_legend->AddEntry(avg_line, Form("Average all trays #left[#splitline{IV      %.2f}{SPS  %.2f}#right]",avg_voltages[0],avg_voltages[1]), "l");
    line_legend->AddEntry(dev_line, "Average #pm 50mV", "l");
    line_legend->AddEntry(batch_line, "Batch Delimeter", "l");
    line_legend->Draw();
  }
  
  
  // Second panel -- difference against nominal
  cpads[0][1]->cd();
  hist_diffnominal_Vpeak->Draw("b p e1 x0 same");
  hist_diffnominal_Vbreakdown->Draw("b p e1 x0 same");
  
  gCanvas_double->SaveAs(Form("../plots/batch_plots/batch_Vbr_trayavg%s.pdf",string_tempcorr_short[flag_run_at_25_celcius]));
  
  // Also report on statistical moments of the resulting distirbutions
  std::cout << "Full Tray Diff to nominal (IV) :: " << proj_diffnominal_Vpeak->GetMean();
  std::cout << " +/- " << proj_diffnominal_Vpeak->GetStdDev() / std::sqrt(n_trays) << std::endl;
  std::cout << "Full Tray Diff to nominal (SPS) :: " << proj_diffnominal_Vbreakdown->GetMean();
  std::cout << " +/- " << proj_diffnominal_Vbreakdown->GetStdDev() / std::sqrt(n_trays) << std::endl;
  
  
  
  delete hist_indexed_Vpeak_tray;
  delete hist_indexed_Vbreakdown_tray;
  delete hist_indexed_Vbreakdown_nominal;
  
}// End of sipm_batch_summary_sheet::makeIndexedTray


// Make a summary plot of the number of outliers in each tray
// with and without systematic errors on the setup (should be found from
// detailed systematic analysis in systematic_analysis_summary.cc)
void makeIndexedOutliers(bool flag_run_at_25_celcius) {
  
  // Todo: 
  // lines for avg in batch
  // legends with info about sigma_syst
  // Add bin for total outliership of all trays
  
  const int n_trays = gReader->GetIV()->size();
  const int lim_trays = 8; // threshold below which to reformat the plot for few trays
  
  // Set up canvas dynamically based on the number of trays
  gCanvas_double->cd();
  gCanvas_double->Clear();
  gCanvas_double->SetCanvasSize(300+50*n_trays, 800);
  cpads.clear();
  cpads.push_back(std::vector<TPad*>());
  cpads[0].push_back(buildPad("index_tray_0", 0, 0.5, 1, 1));
  cpads[0].push_back(buildPad("index_tray_1", 0, 0, 1, 0.5));
  
  // Set up main pad: 300+40*n x 500
  cpads[0][0]->cd();
  const float aspect_ratio = static_cast<float>(300+50*n_trays)/400.;
  gPad->SetTicks(1,1);
  gPad->SetRightMargin((0.00646*n_trays - 0.0248)*TMath::Exp(-0.0633*n_trays));
  gPad->SetLeftMargin(0.03 + 0.0859*TMath::Exp(-0.0819*n_trays));
  gPad->SetTopMargin(0.11);
  gPad->SetBottomMargin(0.005);
  double plot_window_size_x = 1.0 - gPad->GetRightMargin() - gPad->GetLeftMargin();
  
  // Set up secondary pad: 300+40*n x 250
  cpads[0][1]->cd();
  gPad->SetTicks(1,1);
  gPad->SetRightMargin(cpads[0][0]->GetRightMargin());
  gPad->SetLeftMargin(cpads[0][0]->GetLeftMargin());
  gPad->SetTopMargin(0.01);
  if (n_trays > lim_trays) gPad->SetBottomMargin(1.5*0.11);
  else                     gPad->SetBottomMargin(1.5*0.09);
  
  // Initialize Histograms
  char plus_types[2][10] = {"+","#oplus"};
  TH1F* hist_outliers_Vpeak = new TH1F("hist_outliers_Vpeak",
                                       ";Hamamatsu Tray Number;Outliership #pm50 mV [%]",
                                       n_trays, 0, n_trays);
  TH1F* hist_outliers_Vbreakdown = new TH1F("hist_outliers_Vbreakdown",
                                            ";Hamamatsu Tray Number;Outliership #pm50 mV [%]",
                                            n_trays, 0, n_trays);
  TH1F* hist_outliers_syst_Vpeak = new TH1F("hist_outliers_syst_Vpeak",
                                            Form(";Hamamatsu Tray Number;Outliership #pm(50 %s #sigma_{syst}) mV [%%]",
                                                 plus_types[use_quadrature_sum_for_syst_error]),
                                            n_trays, 0, n_trays);
  TH1F* hist_outliers_syst_Vbreakdown = new TH1F("hist_outliers_syst_Vbreakdown",
                                                 Form(";Hamamatsu Tray Number;Outliership #pm(50 %s #sigma_{syst}) mV [%%]",
                                                      plus_types[use_quadrature_sum_for_syst_error]),
                                                 n_trays, 0, n_trays);
  
  // Alphabetize, separate by batch
  int tray_reshuffle_index[n_trays];
  for (int i = 0; i < n_trays; ++i) tray_reshuffle_index[i] = i;
  std::string ref_string;
  for (int i_tray = 0; i_tray < n_trays; ++i_tray) {
    ref_string = gReader->GetTrayStrings()->at(tray_reshuffle_index[i_tray]);
    for (int j_tray = i_tray + 1; j_tray < n_trays; ++j_tray) {
      if (ref_string.compare(gReader->GetTrayStrings()->at(tray_reshuffle_index[j_tray])) > 0) {
        ref_string = gReader->GetTrayStrings()->at(tray_reshuffle_index[j_tray]);
        
        // index swap necessary to ensure that the same tray isn't repeated
        int temp = tray_reshuffle_index[i_tray];
        tray_reshuffle_index[i_tray] = tray_reshuffle_index[j_tray];
        tray_reshuffle_index[j_tray] = temp;
      }
    }// End of next element finding
    
    // Assign to reshuffled list
    ref_string = gReader->GetTrayStrings()->at(tray_reshuffle_index[i_tray]);
  }// End of alphabetize/tray sort
  
  // Gather avg data for tray measurements and add to histogram
  for (int i_tray = 0; i_tray < n_trays; ++i_tray) {
    int i_fill = tray_reshuffle_index[i_tray]; //sorted index
    hist_outliers_Vpeak->GetXaxis()->SetBinLabel(i_tray + 1, gReader->GetTrayStrings()->at(i_fill).c_str());
    hist_outliers_syst_Vpeak->GetXaxis()->SetBinLabel(i_tray + 1, gReader->GetTrayStrings()->at(i_fill).c_str());
    
    // could handle errors more dynamically... Maybe use SDOM on mean to find stat error by looking at means to different outliers?
    
    hist_outliers_Vpeak->SetBinContent(i_tray + 1, (static_cast<double>(countOutliersVpeak(i_fill, flag_run_at_25_celcius)) /
                                                    countValidSiPMs(i_fill) )*100);
    hist_outliers_Vpeak->SetBinError(i_tray + 1, 0.1);
    hist_outliers_Vbreakdown->SetBinContent(i_tray + 1, (static_cast<double>(countOutliersVbreakdown(i_fill, flag_run_at_25_celcius)) /
                                                         countValidSiPMs(i_fill) )*100);
    hist_outliers_Vbreakdown->SetBinError(i_tray + 1, 0.1);
    
    // + extra tolerance for systematic errors (defined above in this method)
    hist_outliers_syst_Vpeak->SetBinContent(i_tray + 1, (static_cast<double>(countOutliersVpeak(i_fill, flag_run_at_25_celcius,
                                                                                                syst_error_results[flag_run_at_25_celcius][0])) /
                                                         countValidSiPMs(i_fill) )*100);
    hist_outliers_syst_Vpeak->SetBinError(i_tray + 1, 0.1);
    hist_outliers_syst_Vbreakdown->SetBinContent(i_tray + 1, (static_cast<double>(countOutliersVbreakdown(i_fill, flag_run_at_25_celcius,
                                                                                                          syst_error_results[flag_run_at_25_celcius][1])) /
                                                              countValidSiPMs(i_fill) )*100);
    hist_outliers_syst_Vbreakdown->SetBinError(i_tray + 1, 0.1);
  }// End of hist filling
  
  // Format histograms
  cpads[0][0]->cd();
  double title_scale = 0.919 - 0.0115*n_trays;
  double plotlim_outliers[2] = {0, 19};
  if (n_trays > lim_trays) hist_outliers_Vpeak->GetXaxis()->SetTitleOffset(1.40);
  hist_outliers_Vpeak->GetYaxis()->SetRangeUser(plotlim_outliers[0], plotlim_outliers[1]);
  hist_outliers_Vpeak->GetYaxis()->SetTitleOffset(0.6 + 0.8/aspect_ratio);
  hist_outliers_Vpeak->GetYaxis()->SetTitleOffset(title_scale*(0.6 + 0.8/aspect_ratio)/1.5);
  hist_outliers_Vpeak->GetYaxis()->SetTitleSize(1.25*hist_outliers_Vpeak->GetYaxis()->GetTitleSize());
  hist_outliers_Vpeak->GetYaxis()->SetLabelSize(1.25*hist_outliers_Vpeak->GetYaxis()->GetLabelSize());
  hist_outliers_Vpeak->GetYaxis()->SetTickLength(plot_window_size_x * 0.5/n_trays);
  hist_outliers_Vpeak->SetLineColor(plot_colors[0]);
  hist_outliers_Vpeak->SetLineWidth(2);
  hist_outliers_Vpeak->SetFillColorAlpha(plot_colors[0],.1);
  hist_outliers_Vpeak->SetMarkerColor(plot_colors[0]);
  hist_outliers_Vpeak->SetMarkerStyle(20);
  hist_outliers_Vpeak->SetMarkerSize(1.0 + 1.0/aspect_ratio);
  hist_outliers_Vpeak->SetBarWidth(0.4);
  hist_outliers_Vpeak->SetBarOffset(0.1);
  hist_outliers_Vpeak->Draw("hist b p0 e x0");
  
  hist_outliers_Vbreakdown->SetLineColor(plot_colors[1]);
  hist_outliers_Vbreakdown->SetLineWidth(2);
  hist_outliers_Vbreakdown->SetFillColorAlpha(plot_colors[1],.1);
  hist_outliers_Vbreakdown->SetMarkerColor(plot_colors[1]);
  hist_outliers_Vbreakdown->SetMarkerStyle(21);
  hist_outliers_Vbreakdown->SetMarkerSize(1.0 + 1.0/aspect_ratio);
  hist_outliers_Vbreakdown->SetBarWidth(0.4);
  hist_outliers_Vbreakdown->SetBarOffset(0.5);
  
  cpads[0][1]->cd();
  if (n_trays > lim_trays) hist_outliers_syst_Vpeak->GetXaxis()->SetTitleOffset(1.40);
  hist_outliers_syst_Vpeak->GetYaxis()->SetRangeUser(plotlim_outliers[0], plotlim_outliers[1]);
  hist_outliers_syst_Vpeak->GetYaxis()->SetTitleOffset(title_scale*(0.6 + 0.8/aspect_ratio)/1.5);
  hist_outliers_syst_Vpeak->GetXaxis()->SetTitleSize(1.5*hist_outliers_syst_Vpeak->GetXaxis()->GetTitleSize());
  hist_outliers_syst_Vpeak->GetXaxis()->SetLabelSize(1.5*hist_outliers_syst_Vpeak->GetXaxis()->GetLabelSize());
  hist_outliers_syst_Vpeak->GetYaxis()->SetTitleSize(1.25*hist_outliers_syst_Vpeak->GetYaxis()->GetTitleSize());
  hist_outliers_syst_Vpeak->GetYaxis()->SetLabelSize(1.25*hist_outliers_syst_Vpeak->GetYaxis()->GetLabelSize());
  hist_outliers_syst_Vpeak->GetYaxis()->SetTickLength(plot_window_size_x * 0.5/n_trays);
  hist_outliers_syst_Vpeak->SetLineColor(plot_colors_alt[0]);
  hist_outliers_syst_Vpeak->SetLineWidth(2);
  hist_outliers_syst_Vpeak->SetFillColorAlpha(plot_colors_alt[0],.1);
  hist_outliers_syst_Vpeak->SetMarkerColor(plot_colors_alt[0]);
  hist_outliers_syst_Vpeak->SetMarkerStyle(53);
  hist_outliers_syst_Vpeak->SetMarkerSize(1.0 + 1.0/aspect_ratio);
  hist_outliers_syst_Vpeak->SetBarWidth(0.4);
  hist_outliers_syst_Vpeak->SetBarOffset(0.1);
  hist_outliers_syst_Vpeak->Draw("hist b p0 e x0");
  
  hist_outliers_syst_Vbreakdown->SetLineColor(plot_colors_alt[1]);
  hist_outliers_syst_Vbreakdown->SetLineWidth(2);
  hist_outliers_syst_Vbreakdown->SetFillColorAlpha(plot_colors_alt[1],.1);
  hist_outliers_syst_Vbreakdown->SetMarkerColor(plot_colors_alt[1]);
  hist_outliers_syst_Vbreakdown->SetMarkerStyle(54);
  hist_outliers_syst_Vbreakdown->SetMarkerSize(1.0 + 1.0/aspect_ratio);
  hist_outliers_syst_Vbreakdown->SetBarWidth(0.4);
  hist_outliers_syst_Vbreakdown->SetBarOffset(0.5);
  
  // Draw reference averaged +/- 50 MV lines, average over all trays
  double avg_voltages[2];
  avg_voltages[0] = getAvgVpeakAllTrays(flag_run_at_25_celcius); //IV
  avg_voltages[1] = getAvgVbreakdownAllTrays(flag_run_at_25_celcius); //SPS
  
  // TObjects for drawing
  TLine* margin_line = new TLine();
  TLine* batch_avg_line_IV = new TLine();
  TLine* batch_avg_line_SPS = new TLine();
  TLine* batch_avg_line_IV_corr = new TLine();
  TLine* batch_avg_line_SPS_corr = new TLine();
  
  // Line formatting
  margin_line->SetLineColor(kBlack);
  batch_avg_line_IV->SetLineColor(plot_colors[0]);
  batch_avg_line_SPS->SetLineColor(plot_colors[1]);
  batch_avg_line_IV->SetLineStyle(7);
  batch_avg_line_SPS->SetLineStyle(3);
  batch_avg_line_IV_corr->SetLineColor(plot_colors_alt[0]);
  batch_avg_line_SPS_corr->SetLineColor(plot_colors_alt[1]);
  batch_avg_line_IV_corr->SetLineStyle(7);
  batch_avg_line_SPS_corr->SetLineStyle(3);
  
  // Allowed Margin/threshold for acceptance
  cpads[0][0]->cd();
  margin_line->DrawLine(0, contract_outlier_margin_percent, n_trays, contract_outlier_margin_percent);
  cpads[0][1]->cd();
  margin_line->DrawLine(0, contract_outlier_margin_percent, n_trays, contract_outlier_margin_percent);
  
  // SiPM batch delimeter lines, dynamic to the input data
  TLine* batch_line = new TLine();
  batch_line->SetLineColor(kGray+1);
  batch_line->SetLineStyle(6);
  std::string last_batch, next_batch;
  std::stringstream traystream;
  float start_of_batch = 0.5;
  for (int i_tray = 0; i_tray <= n_trays; ++i_tray) {
     if (i_tray == n_trays) goto lastbatch;  // catch last batch and draw text, skipping check for strings
    
    // Check if next string denotes a new batch
    traystream = std::stringstream(gReader->GetTrayStrings()->at(tray_reshuffle_index[i_tray]));
    if (i_tray == 0) {getline(traystream, last_batch, '-'); continue;}
    getline(traystream, next_batch, '-');
    
  lastbatch:
    if (last_batch.compare(next_batch) != 0 || i_tray >= n_trays - 1) {
      
      // compute batch average
      double avg_IV_this_batch = (static_cast<double>(countOutliersVpeakBatch(last_batch, flag_run_at_25_celcius, 0))
                                  / countValidSiPMsBatch(last_batch) )*100;
      double avg_PS_this_batch = (static_cast<double>(countOutliersVbreakdownBatch(last_batch, flag_run_at_25_celcius, 0))
                                  / countValidSiPMsBatch(last_batch) )*100;
      double avg_IV_corr_batch = (static_cast<double>(countOutliersVpeakBatch(last_batch, flag_run_at_25_celcius, 
                                                                              syst_error_results[flag_run_at_25_celcius][0]))
                                  / countValidSiPMsBatch(last_batch) )*100;
      double avg_PS_corr_batch = (static_cast<double>(countOutliersVbreakdownBatch(last_batch, flag_run_at_25_celcius, 
                                                                                   syst_error_results[flag_run_at_25_celcius][1]))
                                  / countValidSiPMsBatch(last_batch) )*100;
      
      // draw new batch delimiters/average lines
      cpads[0][1]->cd();
      if (last_batch.compare(next_batch) != 0) batch_line->DrawLine(i_tray, plotlim_outliers[0], i_tray, plotlim_outliers[1]);
      batch_avg_line_IV_corr->DrawLine(std::floor(start_of_batch), avg_IV_corr_batch, i_tray, avg_IV_corr_batch);
      batch_avg_line_SPS_corr->DrawLine(std::floor(start_of_batch), avg_PS_corr_batch, i_tray, avg_PS_corr_batch);
      
      cpads[0][0]->cd();
      if (last_batch.compare(next_batch) != 0) batch_line->DrawLine(i_tray, plotlim_outliers[0], i_tray, plotlim_outliers[1]);
      batch_avg_line_IV->DrawLine(std::floor(start_of_batch), avg_IV_this_batch, i_tray, avg_IV_this_batch);
      batch_avg_line_SPS->DrawLine(std::floor(start_of_batch), avg_PS_this_batch, i_tray, avg_PS_this_batch);
      
      // Label the batch on the plot
      if (i_tray - start_of_batch != 1) {
        double batch_text_x = gPad->GetLeftMargin() + plot_window_size_x * static_cast<float>(start_of_batch)/n_trays + 0.01;
        drawText(Form("Batch %s", last_batch.c_str()), batch_text_x, 0.81, false, kBlack, 0.0375);
        if (last_batch.compare("250717") == 0) drawText("(ORNL)", batch_text_x, 0.77, false, kBlack, 0.0375);
      }
      
      // continue to next batch
      last_batch = next_batch;
      start_of_batch = i_tray;
    }// End of check for new batch
  }// End of batch delimiter lines
  
  // Finish first panel -- raw outliers against margin 50mV
  // assure points sit on top of lines
  cpads[0][0]->cd();
  hist_outliers_Vpeak->Draw("b p e x0 same");
  hist_outliers_Vbreakdown->Draw("hist b p0 e x0 same");
  
  // Legend for labeling the two V_breakdown measurement types
  cpads[0][1]->cd();
  double first_x_margin = gPad->GetLeftMargin() + plot_window_size_x * 5.0/n_trays;
  double base_legend_margin_ticks = gPad->GetLeftMargin() + plot_window_size_x * 0.5/n_trays;
  TLegend* vbd_legend = new TLegend(base_legend_margin_ticks, 0.685, first_x_margin - 0.06/TMath::Log(n_trays), 0.95);
  vbd_legend->SetLineWidth(0);
  vbd_legend->AddEntry(hist_outliers_Vpeak, "IV V_{bd} Uncorrected", "p");
  vbd_legend->AddEntry(hist_outliers_Vbreakdown, "SPS V_{bd} Uncorrected", "p");
  vbd_legend->AddEntry(hist_outliers_syst_Vpeak, "IV V_{bd} Corrected", "p");
  vbd_legend->AddEntry(hist_outliers_syst_Vbreakdown, "SPS V_{bd} Corrected", "p");
  vbd_legend->Draw();
  
  
  // Legend for the lines marking tray average, test sets
  TLegend* line_legend = new TLegend(first_x_margin + 0.02/TMath::Log(n_trays), 0.56, first_x_margin + plot_window_size_x * 5.0/n_trays - 0.02/TMath::Log(n_trays), 0.95);
  line_legend->SetLineWidth(0);
  double avg_IV_all = (static_cast<double>(countOutliersVpeakBatch("-", flag_run_at_25_celcius, 0))
                       / countSiPMsAllTrays() )*100;
  double avg_PS_all = (static_cast<double>(countOutliersVbreakdownBatch("-", flag_run_at_25_celcius, 0))
                       / countSiPMsAllTrays() )*100;
  double avg_IV_corr = (static_cast<double>(countOutliersVpeakBatch("-", flag_run_at_25_celcius,
                                                                    syst_error_results[flag_run_at_25_celcius][0]))
                        / countSiPMsAllTrays() )*100;
  double avg_PS_corr = (static_cast<double>(countOutliersVbreakdownBatch("-", flag_run_at_25_celcius,
                                                                         syst_error_results[flag_run_at_25_celcius][1]))
                       / countSiPMsAllTrays() )*100;
  line_legend->AddEntry(margin_line, Form("Contract Margin (%.1f%%)",contract_outlier_margin_percent), "l");
  line_legend->AddEntry(batch_avg_line_IV, Form("IV Outliers (Total: #color[2]{%.2f}%%)",avg_IV_all), "l");
  line_legend->AddEntry(batch_avg_line_SPS, Form("SPS Outliers (Total: #color[2]{%.2f}%%)",avg_PS_all), "l");
  line_legend->AddEntry(batch_avg_line_IV_corr, Form("IV Corrected (Total: #color[2]{%.2f}%%)",avg_IV_corr), "l");
  line_legend->AddEntry(batch_avg_line_SPS_corr, Form("SPS Corrected (Total: #color[2]{%.2f}%%)",avg_PS_corr), "l");
  line_legend->AddEntry(batch_line, "Batch Delimeter", "l");
  line_legend->Draw();
  
  // Second panel -- outliers including extra tolerance for systematic errors
  cpads[0][1]->cd();
//  hist_outliers_syst_Vpeak->Draw("b p e x0 same");
  hist_outliers_syst_Vbreakdown->Draw("hist b p0 e x0 same");
  
  
  // Draw some text giving info on the setup
  cpads[0][0]->cd();
  double right_text_margin = gPad->GetRightMargin() - (n_trays <= lim_trays)*0.01;
  double left_text_margin = gPad->GetLeftMargin() - (n_trays <= lim_trays)*0.05;
  drawText("#bf{Debrecen} SiPM Test Setup @ #bf{Yale}",           left_text_margin, 0.91, false, kBlack, 0.04);
  drawText("#bf{ePIC} Test Stand",                                left_text_margin, 0.955, false, kBlack, 0.045);
  drawText(Form("Hamamatsu #bf{%s}", Hamamatsu_SiPM_Code),        1.0-right_text_margin, 0.95, true, kBlack, 0.045);
  drawText(Form("%s", string_tempcorr[flag_run_at_25_celcius]),   1.0-right_text_margin, 0.905, true, kBlack, 0.035);
  
  // Save to file
  char string_quadsum_short[2][10] = {"_dirsum","_quadsum"};
  gCanvas_double->SaveAs(Form("../plots/batch_plots/batch_Vbr_outliers%s%s.pdf",
                              string_tempcorr_short[flag_run_at_25_celcius],
                              string_quadsum_short[use_quadrature_sum_for_syst_error]));
  
  delete hist_outliers_Vpeak;
  delete hist_outliers_Vbreakdown;
  delete hist_outliers_syst_Vpeak;
  delete hist_outliers_syst_Vbreakdown;
}// End of sipm_batch_summary_sheet::makeIndexedOutliers


// Make a correlation between tray avg breakdown voltage
// and outlier count, as these things seem to be correlated
//
// TODO return TObjectArray for summary sheet
void makeCorrelationVbrOutliers(bool flag_run_at_25_celcius) {
  const int n_trays = gReader->GetIV()->size();
//  const int lim_trays = 8; // threshold below which to reformat the plot for few trays
  
  // Set up canvas dynamically based on the number of trays
  gCanvas_solo->cd();
  gCanvas_solo->Clear();
  gCanvas_solo->SetCanvasSize(750, 650);
  gCanvas_solo->SetRightMargin(0.03);
  gCanvas_solo->SetLeftMargin(0.10);
  gCanvas_solo->SetTicks(1,1);
  
  
  // Initialize arrays of data + error for plotting
  // Data will be shown as TGraphErrors
  std::vector<float> data_Vbr_IV[2];            // IV Breakdown Voltage per tray
  std::vector<float> errs_Vbr_IV[2];            // IV Breakdown Voltage error
  std::vector<float> data_Vbr_SPS[2];           // SPS Breakdown Voltage per tray
  std::vector<float> errs_Vbr_SPS[2];           // SPS Breakdown Voltage error
  std::vector<float> data_outliership_IV[2];    // Outliership of IV measurement (outliers / total measured SiPMs)
  std::vector<float> errlow_outliership_IV[2];  // Error (lower) on outliership for IV measurement
  std::vector<float> errhig_outliership_IV[2];  // Error (higher)on outliership for IV measurement
  std::vector<float> data_outliership_SPS[2];   // Outliership of SPS measurement (outliers / total measured SiPMs)
  std::vector<float> errlow_outliership_SPS[2];   // Error on outliership for SPS measurement
  std::vector<float> errhig_outliership_SPS[2];   // Error on outliership for SPS measurement
  
  
  
  // Gather avg data for tray measurements and add to histogram
  for (int i_tray = 0; i_tray < n_trays; ++i_tray) {
    bool is_robot = (gReader->GetTrayModes()->at(i_tray) == 1);
    
    // Data for tray average
    data_Vbr_IV[is_robot].push_back(getAvgVpeak(i_tray, flag_run_at_25_celcius));
    data_Vbr_SPS[is_robot].push_back(getAvgVbreakdown(i_tray, flag_run_at_25_celcius));
    
    // Error for trays :: STDev
    errs_Vbr_IV[is_robot].push_back(getStdevVpeak(i_tray, flag_run_at_25_celcius));
    errs_Vbr_SPS[is_robot].push_back(getStdevVbreakdown(i_tray, flag_run_at_25_celcius));
    
    // Data for outliership :: Outliers +/- 50 MV
    data_outliership_IV[is_robot].push_back( (static_cast<double>(countOutliersVpeak(i_tray, flag_run_at_25_celcius)) /
                                              countValidSiPMs(i_tray) )*100);
    data_outliership_SPS[is_robot].push_back( (static_cast<double>(countOutliersVbreakdown(i_tray, flag_run_at_25_celcius)) /
                                               countValidSiPMs(i_tray) )*100);
    
    // Lower error on outliership :: Outliers +/- [50 + syst. err.] MV
    errlow_outliership_IV[is_robot].push_back(data_outliership_IV[is_robot].back() -
                                              (static_cast<double>(countOutliersVpeak(i_tray, flag_run_at_25_celcius, syst_error_results[flag_run_at_25_celcius][0])) /
                                      countValidSiPMs(i_tray) )*100);
    errlow_outliership_SPS[is_robot].push_back(data_outliership_SPS[is_robot].back() -
                                               (static_cast<double>(countOutliersVbreakdown(i_tray, flag_run_at_25_celcius, syst_error_results[flag_run_at_25_celcius][1])) /
                                                countValidSiPMs(i_tray) )*100);
    
    // Upper error on outliership :: Outliers +/- [50 - syst. err.] MV
    errhig_outliership_IV[is_robot].push_back(-data_outliership_IV[is_robot].back() +
                                              (static_cast<double>(countOutliersVpeak(i_tray, flag_run_at_25_celcius, -syst_error_results[flag_run_at_25_celcius][0])) /
                                               countValidSiPMs(i_tray) )*100);
    errhig_outliership_SPS[is_robot].push_back(-data_outliership_SPS[is_robot].back() +
                                               (static_cast<double>(countOutliersVbreakdown(i_tray, flag_run_at_25_celcius, -syst_error_results[flag_run_at_25_celcius][1])) /
                                                countValidSiPMs(i_tray) )*100);
    
    // Correct for rounding errors on converting int to double
    if (std::fabs(errlow_outliership_IV[is_robot].back()) < 1e-5) errlow_outliership_IV[is_robot].back() = 0;
    if (std::fabs(errhig_outliership_IV[is_robot].back()) < 1e-5) errhig_outliership_IV[is_robot].back() = 0;
    if (std::fabs(errlow_outliership_SPS[is_robot].back()) < 1e-5) errlow_outliership_SPS[is_robot].back() = 0;
    if (std::fabs(errhig_outliership_SPS[is_robot].back()) < 1e-5) errhig_outliership_SPS[is_robot].back() = 0;
  }// End of data gathering
  
  
  // Plot as TGraphAsymmErrors
  TGraphAsymmErrors* IV_correlation_errors[2];
  TGraphAsymmErrors* SPS_correlation_errors[2];
  TMultiGraph* IV_correlation_full = new TMultiGraph();
  TMultiGraph* SPS_correlation_full = new TMultiGraph();
  TLegend* leg_correlation[2];
  char robot_string[2][15] = {"cassette","robot"};
  for (int i_robot = 0; i_robot < 2; ++i_robot) {
    // IV correlation
    IV_correlation_errors[i_robot] = new TGraphAsymmErrors(data_Vbr_IV[i_robot].size(),                                                      // n
                                                           data_Vbr_IV[i_robot].data(), data_outliership_IV[i_robot].data(),                 // x, y
                                                           errs_Vbr_IV[i_robot].data(), errs_Vbr_IV[i_robot].data(),                         // err_x_low, err_x_high
                                                           errlow_outliership_IV[i_robot].data(), errhig_outliership_IV[i_robot].data() );   // err_y_low, err_y_high
    IV_correlation_errors[i_robot]->SetName(Form("IV_correlation_errors_%s",robot_string[i_robot]));
    IV_correlation_errors[i_robot]->SetLineColor(color_IV[i_robot]);
    IV_correlation_errors[i_robot]->SetMarkerColor(color_IV[i_robot]);
    IV_correlation_errors[i_robot]->SetMarkerStyle(20 + 33*i_robot);
    IV_correlation_full->Add(IV_correlation_errors[i_robot], "p e1");
    
    // SPS correlation
    SPS_correlation_errors[i_robot] = new TGraphAsymmErrors(data_Vbr_SPS[i_robot].size(),                                                      // n
                                                            data_Vbr_SPS[i_robot].data(), data_outliership_SPS[i_robot].data(),                // x, y
                                                            errs_Vbr_SPS[i_robot].data(), errs_Vbr_SPS[i_robot].data(),                        // err_x_low, err_x_high
                                                            errlow_outliership_SPS[i_robot].data(), errhig_outliership_SPS[i_robot].data() );  // err_y_low, err_y_high
    SPS_correlation_errors[i_robot]->SetName(Form("SPS_correlation_errors_%s",robot_string[i_robot]));
    SPS_correlation_errors[i_robot]->SetLineColor(color_SPS[i_robot]);
    SPS_correlation_errors[i_robot]->SetMarkerColor(color_SPS[i_robot]);
    SPS_correlation_errors[i_robot]->SetMarkerStyle(21 + 33*i_robot);
    SPS_correlation_full->Add(SPS_correlation_errors[i_robot], "p e1");
    
    // Set up legend
    leg_correlation[i_robot] = new TLegend(0.05 + gPad->GetLeftMargin(), 0.8 - gPad->GetTopMargin(),
                                     0.30 + gPad->GetLeftMargin(), 0.95 - gPad->GetTopMargin());
    leg_correlation[i_robot]->SetLineWidth(0);
  }// End of plot construction
  
  
  
  // Draw IV graph
  IV_correlation_full->GetYaxis()->SetRangeUser(0, 20);
  IV_correlation_full->GetXaxis()->SetTitle("Tray Avg. IV Breakdown V_{bd} [V]");
  IV_correlation_full->GetYaxis()->SetTitle("Tray IV Outliership [% SiPMs]");
//  IV_correlation_full->GetXaxis()->SetTitleOffset(1.1);
  IV_correlation_full->Draw("a");
  
  // Draw legend
  leg_correlation[0]->AddEntry(IV_correlation_errors[0], "Cassette IV", "p e");
  leg_correlation[0]->AddEntry(IV_correlation_errors[1], "Robot IV", "p e");
  leg_correlation[0]->Draw();
  
  // Draw text about the setup
  drawText("#bf{Debrecen} SiPM Test Setup @ #bf{Yale}",           gPad->GetLeftMargin(), 0.91, false, kBlack, 0.035);
  drawText("#bf{ePIC} Test Stand",                                gPad->GetLeftMargin(), 0.955, false, kBlack, 0.04);
  drawText(Form("Hamamatsu #bf{%s}", Hamamatsu_SiPM_Code),        1.0-gPad->GetRightMargin(), 0.95, true, kBlack, 0.04);
  drawText(Form("%s", string_tempcorr[flag_run_at_25_celcius]),   1.0-gPad->GetRightMargin(), 0.91, true, kBlack, 0.03);
  drawText(Form("Outliers to %.1f + %.1f^{sys} mV", declare_Vbd_outlier_range*1000, syst_error_results[flag_run_at_25_celcius][0]*1000),
           0.95-gPad->GetRightMargin(), 0.94-gPad->GetTopMargin(), true, kBlack, 0.04);
  if (use_quadrature_sum_for_syst_error)
    drawText("(Sys. added in Quadrature)", 0.95-gPad->GetRightMargin(), 0.89-gPad->GetTopMargin(), true, kBlack, 0.04);
  
  // Export canvas
  gCanvas_solo->SaveAs(Form("../plots/batch_plots/IV_Vbr_Outliers_corrl%s.pdf",
                            string_tempcorr_short[flag_run_at_25_celcius]));
  
  
  
  // Draw SPS graph
  SPS_correlation_full->GetYaxis()->SetRangeUser(0, 30);
  SPS_correlation_full->GetXaxis()->SetTitle("Tray Avg. IV Breakdown V_{bd} [V]");
  SPS_correlation_full->GetYaxis()->SetTitle("Tray SPS Outliership [% SiPMs]");
  SPS_correlation_full->Draw("a");
  
  // Draw legend
  leg_correlation[1]->AddEntry(SPS_correlation_errors[0], "Cassette SPS", "p e");
  leg_correlation[1]->AddEntry(SPS_correlation_errors[1], "Robot SPS", "p e");
  leg_correlation[1]->Draw();
  
  // Draw text about the setup
  drawText("#bf{Debrecen} SiPM Test Setup @ #bf{Yale}",           gPad->GetLeftMargin(), 0.91, false, kBlack, 0.035);
  drawText("#bf{ePIC} Test Stand",                                gPad->GetLeftMargin(), 0.955, false, kBlack, 0.04);
  drawText(Form("Hamamatsu #bf{%s}", Hamamatsu_SiPM_Code),        1.0-gPad->GetRightMargin(), 0.95, true, kBlack, 0.04);
  drawText(Form("%s", string_tempcorr[flag_run_at_25_celcius]),   1.0-gPad->GetRightMargin(), 0.91, true, kBlack, 0.03);
  drawText(Form("Outliers to %.1f + %.1f^{sys} mV", declare_Vbd_outlier_range*1000, syst_error_results[flag_run_at_25_celcius][1]*1000),
           0.95-gPad->GetRightMargin(), 0.94-gPad->GetTopMargin(), true, kBlack, 0.04);
  if (use_quadrature_sum_for_syst_error)
           drawText("(Sys. added in Quadrature)", 0.95-gPad->GetRightMargin(), 0.89-gPad->GetTopMargin(), true, kBlack, 0.04);
  
  // Export canvas
  gCanvas_solo->SaveAs(Form("../plots/batch_plots/SPS_Vbr_Outliers_corrl%s.pdf",
                            string_tempcorr_short[flag_run_at_25_celcius]));
  
}// End of sipm_batch_summary_sheet::makeCorrelationVbrOutliers


//========================================================================== Solo plot generating Macros: SiPM Tray/Test Mappings



// Map the IV V_peak results to the tray poisitons in a 2D grid
// Helpful for checking if strange trends are manufacturing flaws or
// systematic/statistical errors in the testing procedure
void makeTrayMapVpeak(bool flag_run_at_25_celcius) {
  
  gStyle->SetPalette(kSunset);
  gCanvas_solo->Clear();
  gCanvas_solo->SetCanvasSize(750, 600);
  gCanvas_solo->cd();
  gPad->SetTicks(1,1);
  gPad->SetLogy(0);
  gPad->SetRightMargin(0.17);
  gPad->SetLeftMargin(0.085);
  gPad->SetTopMargin(0.11);
  gPad->SetBottomMargin(0.095);
  
  // Iterate over all available data
  for (int i_tray = 0; i_tray < gReader->GetTrayStrings()->size(); ++i_tray) {
    
    // Get averages for z axis range
    double avg_voltage = getAvgVpeak(i_tray, flag_run_at_25_celcius);
    
    // Make map histogram
    int IV_size = gReader->GetIV()->at(i_tray)->IV_Vpeak->size();
    TH2F* map_tray_Vpeak = new TH2F("map_tray_Vpeak",
                                    ";SiPM Tray Column;SiPM Tray Row;Deviation from Tray Avg. #color[2]{#bf{IV}} V_{bd} [V]",
                                    NCOL, 0, NCOL, NROW, 0, NROW);
    for (int i_IV = 0; i_IV < IV_size; ++i_IV) {
      if (flag_run_at_25_celcius) {
        map_tray_Vpeak->SetBinContent(1 + gReader->GetIV()->at(i_tray)->col->at(i_IV),
                                      1 + gReader->GetIV()->at(i_tray)->row->at(i_IV),
                                      gReader->GetIV()->at(i_tray)->IV_Vpeak_25C->at(i_IV) - avg_voltage);
      } else {
        map_tray_Vpeak->SetBinContent(1 + gReader->GetIV()->at(i_tray)->col->at(i_IV),
                                      1 + gReader->GetIV()->at(i_tray)->row->at(i_IV),
                                      gReader->GetIV()->at(i_tray)->IV_Vpeak->at(i_IV) - avg_voltage);
      }
    }
    
    // Plot the map
    map_tray_Vpeak->GetZaxis()->SetRangeUser(-0.16, 0.16);
    map_tray_Vpeak->GetZaxis()->SetTitleOffset(1.7);
    map_tray_Vpeak->GetYaxis()->SetTitleOffset(0.86);
    map_tray_Vpeak->Draw("colz");
    
    // Draw some text giving info on the setup
    drawText("#bf{ePIC} Test Stand", gPad->GetLeftMargin(), 0.95, false, kBlack, 0.035);
    drawText("#bf{Debrecen} SiPM Test Setup @ #bf{Yale}", gPad->GetLeftMargin(), 0.903, false, kBlack, 0.035);
    drawText(Form("Hamamatsu #bf{%s} Tray #%s", Hamamatsu_SiPM_Code, gReader->GetTrayStrings()->at(i_tray).c_str()), 0.99, 0.955, true, kBlack, 0.035);
    drawText(Form("%s", string_tempcorr[flag_run_at_25_celcius]), 0.99, 0.915, true, kBlack, 0.03);
    
    // Save the map
    gCanvas_solo->SaveAs(Form("../plots/single_plots/mapped_tray%s/%s_traymap_IV_Vbr%s.pdf",
                              string_tempcorr_short[flag_run_at_25_celcius],
                              gReader->GetTrayStrings()->at(i_tray).c_str(),
                              string_tempcorr_short[flag_run_at_25_celcius]));
    
    delete map_tray_Vpeak;
  }
  return;
}// End of sipm_batch_summary_sheet::makeTrayMapVpeak



// Map the SPS V_breakdown results to the tray poisitons in a 2D grid
// Helpful for checking if strange trends are manufacturing flaws or
// systematic/statistical errors in the testing procedure
void makeTrayMapVbreakdown(bool flag_run_at_25_celcius) {
  
  gStyle->SetPalette(kSunset);
  gCanvas_solo->Clear();
  gCanvas_solo->SetCanvasSize(750, 600);
  gCanvas_solo->cd();
  gPad->SetTicks(1,1);
  gPad->SetLogy(0);
  gPad->SetRightMargin(0.17);
  gPad->SetLeftMargin(0.085);
  gPad->SetTopMargin(0.11);
  gPad->SetBottomMargin(0.095);
  
  // Iterate over all available data
  for (int i_tray = 0; i_tray < gReader->GetTrayStrings()->size(); ++i_tray) {
    
    // Get averages for z axis range
    double avg_voltage = getAvgVbreakdown(i_tray, flag_run_at_25_celcius);
    
    // Make map histogram
    int SPS_size = gReader->GetSPS()->at(i_tray)->SPS_Vbd->size();
    TH2F* map_tray_Vbreakdown = new TH2F("map_tray_Vbreakdown",
                                         ";SiPM Tray Column;SiPM Tray Row;Deviation from Tray Avg. #color[2]{#bf{SPS}} V_{bd} [V]",
                                         NCOL, 0, NCOL, NROW, 0, NROW);
    for (int i_SPS = 0; i_SPS < SPS_size; ++i_SPS) {
      if (flag_run_at_25_celcius) {
        map_tray_Vbreakdown->SetBinContent(1 + gReader->GetSPS()->at(i_tray)->col->at(i_SPS),
                                           1 + gReader->GetSPS()->at(i_tray)->row->at(i_SPS),
                                           gReader->GetSPS()->at(i_tray)->SPS_Vbd_25C->at(i_SPS) - avg_voltage);
      } else {
        map_tray_Vbreakdown->SetBinContent(1 + gReader->GetSPS()->at(i_tray)->col->at(i_SPS),
                                           1 + gReader->GetSPS()->at(i_tray)->row->at(i_SPS),
                                           gReader->GetSPS()->at(i_tray)->SPS_Vbd->at(i_SPS) - avg_voltage);
      }
    }
    
    // Plot the map
    map_tray_Vbreakdown->GetZaxis()->SetRangeUser(-0.16, 0.16);
    map_tray_Vbreakdown->GetZaxis()->SetTitleOffset(1.7);
    map_tray_Vbreakdown->GetYaxis()->SetTitleOffset(0.86);
    map_tray_Vbreakdown->Draw("colz");
    
    // Draw some text giving info on the setup
    drawText("#bf{ePIC} Test Stand", gPad->GetLeftMargin(), 0.95, false, kBlack, 0.035);
    drawText("#bf{Debrecen} SiPM Test Setup @ #bf{Yale}", gPad->GetLeftMargin(), 0.903, false, kBlack, 0.035);
    drawText(Form("Hamamatsu #bf{%s} Tray #%s", Hamamatsu_SiPM_Code, gReader->GetTrayStrings()->at(i_tray).c_str()), 0.99, 0.955, true, kBlack, 0.035);
    drawText(Form("%s", string_tempcorr[flag_run_at_25_celcius]), 0.99, 0.915, true, kBlack, 0.03);
    
    // Save the map
    gCanvas_solo->SaveAs(Form("../plots/single_plots/mapped_tray%s/%s_traymap_SPS_Vbr%s.pdf",
                              string_tempcorr_short[flag_run_at_25_celcius],
                              gReader->GetTrayStrings()->at(i_tray).c_str(),
                              string_tempcorr_short[flag_run_at_25_celcius]));
    
    delete map_tray_Vbreakdown;
  }
  return;
  
}// End of sipm_batch_summary_sheet::makeTrayMapVbreakdown



// Map the IV V_peak results to the cassette test poisitons in a 2D grid
// Helpful for checking if strange trends are manufacturing flaws or
// systematic/statistical errors in the testing procedure
void makeTestMapVpeak(bool flag_run_at_25_celcius) {
  
  gStyle->SetPalette(kSunset);
  gCanvas_solo->Clear();
  gCanvas_solo->SetCanvasSize(1200, 600);
  gCanvas_solo->cd();
  gPad->SetTicks(1,1);
  gPad->SetLogy(0);
  gPad->SetRightMargin(0.13);
  gPad->SetLeftMargin(0.05);
  gPad->SetBottomMargin(0.08);
  gPad->SetTopMargin(0.11);
  
  // Iterate over all available data
  for (int i_tray = 0; i_tray < gReader->GetTrayStrings()->size(); ++i_tray) {
    
    // Get averages for z axis range
    double avg_voltage = getAvgVpeak(i_tray, flag_run_at_25_celcius);
    
    // Make map histogram
    int IV_size = gReader->GetIV()->at(i_tray)->IV_Vpeak->size();
    TH2F* map_test_Vpeak = new TH2F("map_test_Vpeak",
                                    ";Cassette Index;IV Test Set;Deviation from Tray Avg. #color[2]{#bf{IV}} V_{bd} [V]",
                                    32, 0, 32, 15, 0, 15);
    for (int i_IV = 0; i_IV < IV_size; ++i_IV) {
      if (flag_run_at_25_celcius) {
        map_test_Vpeak->Fill(i_IV % 32, i_IV / 32,
                             gReader->GetIV()->at(i_tray)->IV_Vpeak_25C->at(i_IV) - avg_voltage);
      } else {
        map_test_Vpeak->Fill(i_IV % 32, i_IV / 32,
                             gReader->GetIV()->at(i_tray)->IV_Vpeak->at(i_IV) - avg_voltage);
      }
    }for (int i_fill = IV_size; i_fill < 32*15; ++i_fill)
      map_test_Vpeak->SetBinContent(i_fill % 32 + 1, i_fill / 32 + 1, -1);
    
    // Plot the map
    map_test_Vpeak->GetZaxis()->SetRangeUser(-0.16, 0.16);
    map_test_Vpeak->GetZaxis()->SetTitleOffset(1.1);
    map_test_Vpeak->GetYaxis()->SetTitleOffset(0.6);
    map_test_Vpeak->Draw("colz");
    
    // Draw some text giving info on the setup
    drawText("#bf{ePIC} Test Stand", gPad->GetLeftMargin(), 0.95, false, kBlack, 0.045);
    drawText("#bf{Debrecen} SiPM Test Setup @ #bf{Yale}", gPad->GetLeftMargin(), 0.903, false, kBlack, 0.045);
    drawText(Form("Hamamatsu #bf{%s} Tray #%s", Hamamatsu_SiPM_Code, gReader->GetTrayStrings()->at(i_tray).c_str()), 1-gPad->GetRightMargin(), 0.955, true, kBlack, 0.045);
    drawText(Form("%s", string_tempcorr[flag_run_at_25_celcius]), 1-gPad->GetRightMargin(), 0.907, true, kBlack, 0.04);
    
    // Save the map
    gCanvas_solo->SaveAs(Form("../plots/single_plots/mapped_test%s/%s_testmap_IV_Vbr%s.pdf",
                              string_tempcorr_short[flag_run_at_25_celcius],
                              gReader->GetTrayStrings()->at(i_tray).c_str(),
                              string_tempcorr_short[flag_run_at_25_celcius]));
    
    delete map_test_Vpeak;
  }
  return;
}// End of sipm_batch_summary_sheet::makeTestMapVpeak



// Map the SPS V_breakdown results to the tray poisitons in a 2D grid
// Helpful for checking if strange trends are manufacturing flaws or
// systematic/statistical errors in the testing procedure
void makeTestMapVbreakdown(bool flag_run_at_25_celcius) {
  
  gStyle->SetPalette(kSunset);
  gCanvas_solo->Clear();
  gCanvas_solo->SetCanvasSize(1200, 600);
  gCanvas_solo->cd();
  gPad->SetTicks(1,1);
  gPad->SetLogy(0);
  gPad->SetRightMargin(0.13);
  gPad->SetLeftMargin(0.05);
  gPad->SetBottomMargin(0.08);
  gPad->SetTopMargin(0.11);
  
  // Iterate over all available data
  for (int i_tray = 0; i_tray < gReader->GetTrayStrings()->size(); ++i_tray) {
    
    // Get averages for z axis range
    double avg_voltage = getAvgVbreakdown(i_tray, flag_run_at_25_celcius);
    
    // Make map histogram
    int SPS_size = gReader->GetSPS()->at(i_tray)->SPS_Vbd->size();
    TH2F* map_test_Vbreakdown = new TH2F("map_test_Vbreakdown",
                                         ";Cassette Index;SPS Test Set;Deviation from Tray Avg. #color[2]{#bf{SPS}} V_{bd} [V]",
                                         32, 0, 32, 15, 0, 15);
    for (int i_SPS = 0; i_SPS < SPS_size; ++i_SPS) {
      if (flag_run_at_25_celcius) {
        map_test_Vbreakdown->Fill(i_SPS % 32, i_SPS / 32,
                                  gReader->GetSPS()->at(i_tray)->SPS_Vbd_25C->at(i_SPS) - avg_voltage);
      } else {
        map_test_Vbreakdown->Fill(i_SPS % 32, i_SPS / 32,
                                  gReader->GetSPS()->at(i_tray)->SPS_Vbd->at(i_SPS) - avg_voltage);
      }
    } for (int i_fill = SPS_size; i_fill < 32*15; ++i_fill)
      map_test_Vbreakdown->SetBinContent(i_fill % 32 + 1, i_fill / 32 + 1, -1);
    
    // Plot the map
    map_test_Vbreakdown->GetZaxis()->SetRangeUser(-0.16, 0.16);
    map_test_Vbreakdown->GetZaxis()->SetTitleOffset(1.1);
    map_test_Vbreakdown->GetYaxis()->SetTitleOffset(0.6);
    map_test_Vbreakdown->Draw("colz");
    
    // Draw some text giving info on the setup
    drawText("#bf{ePIC} Test Stand", gPad->GetLeftMargin(), 0.95, false, kBlack, 0.045);
    drawText("#bf{Debrecen} SiPM Test Setup @ #bf{Yale}", gPad->GetLeftMargin(), 0.903, false, kBlack, 0.045);
    drawText(Form("Hamamatsu #bf{%s} Tray #%s", Hamamatsu_SiPM_Code, gReader->GetTrayStrings()->at(i_tray).c_str()), 1-gPad->GetRightMargin(), 0.955, true, kBlack, 0.045);
    drawText(Form("%s", string_tempcorr[flag_run_at_25_celcius]), 1-gPad->GetRightMargin(), 0.907, true, kBlack, 0.04);
    
    // Save the map
    gCanvas_solo->SaveAs(Form("../plots/single_plots/mapped_test%s/%s_testmap_SPS_Vbr%s.pdf",
                              string_tempcorr_short[flag_run_at_25_celcius],
                              gReader->GetTrayStrings()->at(i_tray).c_str(),
                              string_tempcorr_short[flag_run_at_25_celcius]));
    
    delete map_test_Vbreakdown;
  }
  return;
  
}// End of sipm_batch_summary_sheet::makeTestMapVbreakdown




#define userow

// Explore whether SiPMs in one position of the tray tend to be outliers more often
void makeTrayMapOutliership(bool flag_run_at_25_celcius) {
  
  gStyle->SetPalette(kSunset);
  gCanvas_solo->Clear();
  gCanvas_solo->SetCanvasSize(750, 600);
  gCanvas_solo->cd();
  gPad->SetTicks(1,1);
  gPad->SetLogy(0);
  gPad->SetRightMargin(0.17);
  gPad->SetLeftMargin(0.085);
  gPad->SetTopMargin(0.11);
  gPad->SetBottomMargin(0.095);
  
  // count the number of robot and cassette trays
  int ntray[2] = {0};
  for (int i_tray = 0; i_tray < gReader->GetTrayStrings()->size(); ++i_tray) ++ntray[gReader->GetTrayModes()->at(i_tray)];
  
  for (int i_cass = 0; i_cass < 2; ++i_cass) {
    
    TH2F* nlocal_SiPM = new TH2F(Form("hist_count_SiPMs_%s", string_testmode[i_cass]),
                                 Form(";SiPM Tray Column;SiPM Tray Row;Total Good SiPM Measurements"),
                                 NCOL, 0, NCOL, NROW, 0, NROW);
    TH2F* map_tray_outliers_IV = new TH2F(Form("map_tray_outliers_IV_%s", string_testmode[i_cass]),
                                          Form(";SiPM Tray Column;SiPM Tray Row;Average #color[2]{#bf{IV}} V_{bd} Outliership among %i Trays [V]",
                                               ntray[i_cass]),
                                          NCOL, 0, NCOL, NROW, 0, NROW);
    TH2F* map_tray_outliers_PS = new TH2F(Form("map_tray_outliers_SPS_%s", string_testmode[i_cass]),
                                          Form(";SiPM Tray Column;SiPM Tray Row;Average #color[2]{#bf{SPS}} V_{bd} Outliership among %i Trays [V]",
                                               ntray[i_cass]),
                                          NCOL, 0, NCOL, NROW, 0, NROW);
    
    TH1F* indexed_outliers_IV = new TH1F(Form("indexed_outliers_IV_%s", string_testmode[i_cass]),
                                         ";SiPM Index;Average V_{bd} Outliership [V]",
                                         460, 0, 460);
    indexed_outliers_IV->SetMarkerColor(plot_colors[0]);
    indexed_outliers_IV->SetMarkerStyle(20);
//    indexed_outliers_IV->SetMarkerStyle(24);
    TH1F* indexed_outliers_PS = new TH1F(Form("indexed_outliers_SPS_%s", string_testmode[i_cass]),
                                         Form(";SiPM Index;Average V_{bd} Outliership among %i Trays [V]",
                                              ntray[i_cass]),
                                         460, 0, 460);
    indexed_outliers_PS->SetMarkerColor(plot_colors[1]);
//    indexed_outliers_PS->SetMarkerStyle(21);
    indexed_outliers_PS->SetMarkerStyle(25);
    
    
    TH1F* indexed_outliers_IV_mod = new TH1F(Form("indexed_outliers_IV_%s", string_testmode[i_cass]),
                                         Form(";SiPM Index;Average V_{bd} Outliership among %i Trays [V]",
                                              ntray[i_cass]),
                                         23, 0, 23);
    indexed_outliers_IV_mod->SetMarkerColor(plot_colors[0]);
    indexed_outliers_IV_mod->SetMarkerStyle(20);
    TH1F* indexed_outliers_PS_mod = new TH1F(Form("indexed_outliers_SPS_%s", string_testmode[i_cass]),
                                         Form(";SiPM Index;Average V_{bd} Outliership among %i Trays [V]",
                                              ntray[i_cass]),
                                         23, 0, 23);
    indexed_outliers_PS_mod->SetMarkerColor(plot_colors[1]);
    indexed_outliers_PS_mod->SetMarkerStyle(21);
    
    
    // Iterate over all available data
    for (int i_tray = 0; i_tray < gReader->GetTrayStrings()->size(); ++i_tray) {
      if (gReader->GetTrayModes()->at(i_tray) != i_cass) continue;
      
      // Get averages for z axis range
      double avg_voltage[2] = {
        getAvgVpeak(i_tray, flag_run_at_25_celcius),
        getAvgVbreakdown(i_tray, flag_run_at_25_celcius)
      };
      
      // Make map histogram
      for (int i_SiPM = 0; i_SiPM < 460; ++i_SiPM) {
        if (gReader->GetSPS()->at(i_tray)->SPS_Vbd->at(i_SiPM) < 0) continue;
        
        // Keep track of the number of good SiPMs in each bin
        nlocal_SiPM->Fill(gReader->GetSPS()->at(i_tray)->col->at(i_SiPM),
                          gReader->GetSPS()->at(i_tray)->row->at(i_SiPM));
        
        if (flag_run_at_25_celcius) { // *----- Not temperature corrected
          map_tray_outliers_IV->Fill(gReader->GetIV()->at(i_tray)->col->at(i_SiPM),
                                     gReader->GetIV()->at(i_tray)->row->at(i_SiPM),
                                     gReader->GetIV()->at(i_tray)->IV_Vpeak_25C->at(i_SiPM) - avg_voltage[0]);
          map_tray_outliers_PS->Fill(gReader->GetSPS()->at(i_tray)->col->at(i_SiPM),
                                     gReader->GetSPS()->at(i_tray)->row->at(i_SiPM),
                                     gReader->GetSPS()->at(i_tray)->SPS_Vbd_25C->at(i_SiPM) - avg_voltage[1]);
          
          indexed_outliers_IV->Fill(23*(gReader->GetSPS()->at(i_tray)->row->at(i_SiPM)) +
                                    gReader->GetSPS()->at(i_tray)->col->at(i_SiPM),
                                    gReader->GetIV()->at(i_tray)->IV_Vpeak_25C->at(i_SiPM) - avg_voltage[0]);
          indexed_outliers_PS->Fill(23*(gReader->GetSPS()->at(i_tray)->row->at(i_SiPM)) +
                                    gReader->GetSPS()->at(i_tray)->col->at(i_SiPM),
                                    gReader->GetSPS()->at(i_tray)->SPS_Vbd_25C->at(i_SiPM) - avg_voltage[1]);
          
#ifdef userow
          indexed_outliers_IV_mod->Fill(gReader->GetSPS()->at(i_tray)->col->at(i_SiPM),
                                        gReader->GetIV()->at(i_tray)->IV_Vpeak_25C->at(i_SiPM) - avg_voltage[0]);
          indexed_outliers_PS_mod->Fill(gReader->GetSPS()->at(i_tray)->col->at(i_SiPM),
                                        gReader->GetSPS()->at(i_tray)->SPS_Vbd_25C->at(i_SiPM) - avg_voltage[1]);
#else
          indexed_outliers_IV_mod->Fill(gReader->GetSPS()->at(i_tray)->row->at(i_SiPM),
                                        gReader->GetIV()->at(i_tray)->IV_Vpeak_25C->at(i_SiPM) - avg_voltage[0]);
          indexed_outliers_PS_mod->Fill(gReader->GetSPS()->at(i_tray)->row->at(i_SiPM),
                                        gReader->GetSPS()->at(i_tray)->SPS_Vbd_25C->at(i_SiPM) - avg_voltage[1]);
#endif
        } else {                      // *----- Temperature corrected
          map_tray_outliers_IV->Fill(gReader->GetIV()->at(i_tray)->col->at(i_SiPM),
                                     gReader->GetIV()->at(i_tray)->row->at(i_SiPM),
                                     gReader->GetIV()->at(i_tray)->IV_Vpeak->at(i_SiPM) - avg_voltage[0]);
          map_tray_outliers_PS->Fill(gReader->GetSPS()->at(i_tray)->col->at(i_SiPM),
                                     gReader->GetSPS()->at(i_tray)->row->at(i_SiPM),
                                     gReader->GetSPS()->at(i_tray)->SPS_Vbd->at(i_SiPM) - avg_voltage[1]);
          
          indexed_outliers_IV->Fill(23*(gReader->GetSPS()->at(i_tray)->row->at(i_SiPM)) +
                                    gReader->GetSPS()->at(i_tray)->col->at(i_SiPM),
                                    gReader->GetIV()->at(i_tray)->IV_Vpeak->at(i_SiPM) - avg_voltage[0]);
          indexed_outliers_PS->Fill(23*(gReader->GetSPS()->at(i_tray)->row->at(i_SiPM)) +
                                    gReader->GetSPS()->at(i_tray)->col->at(i_SiPM),
                                    gReader->GetSPS()->at(i_tray)->SPS_Vbd->at(i_SiPM) - avg_voltage[1]);
          
#ifdef userow
          indexed_outliers_IV_mod->Fill(gReader->GetSPS()->at(i_tray)->col->at(i_SiPM),
                                        gReader->GetIV()->at(i_tray)->IV_Vpeak->at(i_SiPM) - avg_voltage[0]);
          indexed_outliers_PS_mod->Fill(gReader->GetSPS()->at(i_tray)->col->at(i_SiPM),
                                        gReader->GetSPS()->at(i_tray)->SPS_Vbd->at(i_SiPM) - avg_voltage[1]);
#else
          indexed_outliers_IV_mod->Fill(gReader->GetSPS()->at(i_tray)->row->at(i_SiPM),
                                        gReader->GetIV()->at(i_tray)->IV_Vpeak->at(i_SiPM) - avg_voltage[0]);
          indexed_outliers_PS_mod->Fill(gReader->GetSPS()->at(i_tray)->row->at(i_SiPM),
                                        gReader->GetSPS()->at(i_tray)->SPS_Vbd->at(i_SiPM) - avg_voltage[1]);
#endif
        }// End of temp corr switch
      }// End of SiPM loop for this tray
    }// End of tray loop
    
    // Scale each entry by the count of good tests
    for (int r = 1; r <= 23; ++r) for (int c = 1; c <= 20; ++c) {
      if (nlocal_SiPM->GetBinContent(r, c) == 0) continue;
      map_tray_outliers_IV->SetBinContent(r, c, map_tray_outliers_IV->GetBinContent(r, c) / nlocal_SiPM->GetBinContent(r, c));
      map_tray_outliers_PS->SetBinContent(r, c, map_tray_outliers_PS->GetBinContent(r, c) / nlocal_SiPM->GetBinContent(r, c));
      
      
      indexed_outliers_IV->SetBinContent(23*(c-1) + r, indexed_outliers_IV->GetBinContent(23*(c-1) + r) / nlocal_SiPM->GetBinContent(r, c));
      indexed_outliers_PS->SetBinContent(23*(c-1) + r, indexed_outliers_PS->GetBinContent(23*(c-1) + r) / nlocal_SiPM->GetBinContent(r, c));
      
      
#ifdef userow
      if (c != 1) continue;
      indexed_outliers_IV_mod->SetBinContent(r, indexed_outliers_IV_mod->GetBinContent(r) / (nlocal_SiPM->GetBinContent(r, c) * 20));
      indexed_outliers_PS_mod->SetBinContent(r, indexed_outliers_PS_mod->GetBinContent(r) / (nlocal_SiPM->GetBinContent(r, c) * 20));
#else
      if (r != 1) continue;
      indexed_outliers_IV_mod->SetBinContent(c, indexed_outliers_IV_mod->GetBinContent(c) / (nlocal_SiPM->GetBinContent(r, c) * 23));
      indexed_outliers_PS_mod->SetBinContent(c, indexed_outliers_PS_mod->GetBinContent(c) / (nlocal_SiPM->GetBinContent(r, c) * 23));
#endif
    }// End of rescale
    
    
    // *----- Draw and save the figures
    
    // SiPM good test count
    nlocal_SiPM->GetZaxis()->SetRangeUser(nlocal_SiPM->GetMinimum() - 5, ntray[i_cass] + 5);
    nlocal_SiPM->GetZaxis()->SetTitleOffset(1.7);
    nlocal_SiPM->GetYaxis()->SetTitleOffset(0.86);
    nlocal_SiPM->Draw("colz");
    
    // Draw some text giving info on the setup
    drawText("#bf{ePIC} Test Stand", gPad->GetLeftMargin(), 0.95, false, kBlack, 0.035);
    drawText("#bf{Debrecen} SiPM Test Setup @ #bf{Yale}", gPad->GetLeftMargin(), 0.903, false, kBlack, 0.035);
    drawText(Form("Hamamatsu #bf{%s} [#color[2]{%s}]", Hamamatsu_SiPM_Code, string_testmode[i_cass]), 0.99, 0.955, true, kBlack, 0.035);
    drawText(Form("%s", string_tempcorr[flag_run_at_25_celcius]), 0.99, 0.915, true, kBlack, 0.03);
    
    // Save the map
    gCanvas_solo->SaveAs(Form("../plots/single_plots/mapped_tray_outliers%s/trayhist_good_tests_%s%s.pdf",
                              string_tempcorr_short[flag_run_at_25_celcius],
                              string_testmode[i_cass],
                              string_tempcorr_short[flag_run_at_25_celcius]));
    
    
    // SiPM IV outliership
    map_tray_outliers_IV->GetZaxis()->SetRangeUser(-0.05, 0.05);
    map_tray_outliers_IV->GetZaxis()->SetTitleOffset(1.7);
    map_tray_outliers_IV->GetYaxis()->SetTitleOffset(0.86);
    map_tray_outliers_IV->Draw("colz");
    
    // Draw some text giving info on the setup
    drawText("#bf{ePIC} Test Stand", gPad->GetLeftMargin(), 0.95, false, kBlack, 0.035);
    drawText("#bf{Debrecen} SiPM Test Setup @ #bf{Yale}", gPad->GetLeftMargin(), 0.903, false, kBlack, 0.035);
    drawText(Form("Hamamatsu #bf{%s} [#color[2]{%s}]", Hamamatsu_SiPM_Code, string_testmode[i_cass]), 0.99, 0.955, true, kBlack, 0.035);
    drawText(Form("%s", string_tempcorr[flag_run_at_25_celcius]), 0.99, 0.915, true, kBlack, 0.03);
    
    // Save the map
    gCanvas_solo->SaveAs(Form("../plots/single_plots/mapped_tray_outliers%s/traymap_IV_outliership_%s%s.pdf",
                              string_tempcorr_short[flag_run_at_25_celcius],
                              string_testmode[i_cass],
                              string_tempcorr_short[flag_run_at_25_celcius]));
    
    
    // SiPM SPS outliership
    map_tray_outliers_PS->GetZaxis()->SetRangeUser(-0.05, 0.05);
    map_tray_outliers_PS->GetZaxis()->SetTitleOffset(1.7);
    map_tray_outliers_PS->GetYaxis()->SetTitleOffset(0.86);
    map_tray_outliers_PS->Draw("colz");
    
    // Draw some text giving info on the setup
    drawText("#bf{ePIC} Test Stand", gPad->GetLeftMargin(), 0.95, false, kBlack, 0.035);
    drawText("#bf{Debrecen} SiPM Test Setup @ #bf{Yale}", gPad->GetLeftMargin(), 0.903, false, kBlack, 0.035);
    drawText(Form("Hamamatsu #bf{%s} [#color[2]{%s}]", Hamamatsu_SiPM_Code, string_testmode[i_cass]), 0.99, 0.955, true, kBlack, 0.035);
    drawText(Form("%s", string_tempcorr[flag_run_at_25_celcius]), 0.99, 0.915, true, kBlack, 0.03);
    
    // Save the map
    gCanvas_solo->SaveAs(Form("../plots/single_plots/mapped_tray_outliers%s/traymap_SPS_outliership_%s%s.pdf",
                              string_tempcorr_short[flag_run_at_25_celcius],
                              string_testmode[i_cass],
                              string_tempcorr_short[flag_run_at_25_celcius]));
    
    // zero line
    TLine* zero_line = new TLine();
    zero_line->SetLineColor(kGray);
    zero_line->SetLineColor(kGray);
    
    // Indexed map over the test time
    gPad->SetTopMargin(0.03);
    gPad->SetLeftMargin(0.15);
    gPad->SetRightMargin(0.03);
    TF1 *f1 = new TF1("f1", "[0] + [1]*(x - 230)", 0, 460);
    f1->SetLineColor(kRed + 2);
    f1->SetLineStyle(9);
    f1->SetLineWidth(4);
//    f1->SetLineColor(plot_colors[0]);
    TF1 *f2 = new TF1("f2", "[0] + [1]*(x - 230)", 0, 460);
    f2->SetLineColor(plot_colors[1]);
    indexed_outliers_IV->Fit(f1, "QRG");
    indexed_outliers_PS->Fit(f2, "QRG");
    indexed_outliers_IV->GetXaxis()->SetRangeUser(-35, 495);
    TH1F* hist_range = new TH1F("test", ";;;",1, -5, 465);
    hist_range->GetXaxis()->SetTitle(indexed_outliers_IV->GetXaxis()->GetTitle());
    hist_range->GetYaxis()->SetTitle(indexed_outliers_IV->GetYaxis()->GetTitle());
    hist_range->GetYaxis()->SetRangeUser(-0.03, 0.03);
    hist_range->Draw("hist");
    
    gPad->Update();
    zero_line->DrawLine(gPad->GetUxmin(), 0, gPad->GetUxmax(), 0);
    indexed_outliers_IV->Draw("hist p same");
    indexed_outliers_PS->Draw("hist p same");
    f1->Draw("same");
//    f2->Draw("same");
    
    TLegend* leg_temp = new TLegend(0.7, 0.15, 0.9, 0.35);
    leg_temp->SetLineWidth(0);
    leg_temp->AddEntry(f1, "Linear Fit", "l");
    leg_temp->AddEntry(indexed_outliers_IV, "IV", "p");
    leg_temp->AddEntry(indexed_outliers_PS, "SPS", "p");
    leg_temp->Draw();
    
    std::cout << "IV: func " << f1->GetParameter(0) << " + " << f1->GetParameter(1) <<  "* (x - 230)" << std::endl;
    std::cout << " -> Fit range [0] = " << f1->Eval(0) << ", [460] = " << f1->Eval(460) << std::endl;
    std::cout << "PS: func " << f2->GetParameter(0) << " + " << f2->GetParameter(1) <<  "* (x - 230)" << std::endl;
    std::cout << " -> Fit range [0] = " << f2->Eval(0) << ", [460] = " << f2->Eval(460) << std::endl;
    
    
    // Draw some text giving info on the setup
//    drawText("#bf{ePIC} Test Stand", gPad->GetLeftMargin(), 0.95, false, kBlack, 0.035);
//    drawText("#bf{Debrecen} SiPM Test Setup @ #bf{Yale}", gPad->GetLeftMargin(), 0.903, false, kBlack, 0.035);
//    drawText(Form("Hamamatsu #bf{%s} [#color[2]{%s}]", Hamamatsu_SiPM_Code, string_testmode[i_cass]), 0.99, 0.955, true, kBlack, 0.035);
//    drawText(Form("%s", string_tempcorr[flag_run_at_25_celcius]), 0.99, 0.915, true, kBlack, 0.03);
    
    // Save the map
    gCanvas_solo->SaveAs(Form("../plots/single_plots/mapped_tray_outliers%s/indexed_outliership_%s%s.pdf",
                              string_tempcorr_short[flag_run_at_25_celcius],
                              string_testmode[i_cass],
                              string_tempcorr_short[flag_run_at_25_celcius]));
    
    
    // Indexed map over the test time
    TF1 *f1_mod = new TF1("f1_mod", "[0] + [1]*x", 0, 460);
    f1_mod->SetLineColor(plot_colors[0]);
    TF1 *f2_mod = new TF1("f2_mod", "[0] + [1]*x", 0, 460);
    f2_mod->SetLineColor(plot_colors[1]);
    indexed_outliers_IV_mod->Fit(f1_mod, "QRG");
    indexed_outliers_PS_mod->Fit(f2_mod, "QRG");
    indexed_outliers_IV_mod->Draw("hist p ");
    indexed_outliers_PS_mod->Draw("hist p same");
    f1_mod->Draw("same");
    f2_mod->Draw("same");
    
    
    std::cout << "IV: func " << f1_mod->GetParameter(0) << " + " << f1_mod->GetParameter(1) <<  "* (x)" << std::endl;
    std::cout << " -> Fit range [0] = " << f1_mod->Eval(0) << ", [460] = " << f1_mod->Eval(460) << std::endl;
    std::cout << "PS: func " << f2_mod->GetParameter(0) << " + " << f2_mod->GetParameter(1) <<  "* (x)" << std::endl;
    std::cout << " -> Fit range [0] = " << f2_mod->Eval(0) << ", [460] = " << f2_mod->Eval(460) << std::endl;
    
    
    // Draw some text giving info on the setup
    drawText("#bf{ePIC} Test Stand", gPad->GetLeftMargin(), 0.95, false, kBlack, 0.035);
    drawText("#bf{Debrecen} SiPM Test Setup @ #bf{Yale}", gPad->GetLeftMargin(), 0.903, false, kBlack, 0.035);
    drawText(Form("Hamamatsu #bf{%s} [#color[2]{%s}]", Hamamatsu_SiPM_Code, string_testmode[i_cass]), 0.99, 0.955, true, kBlack, 0.035);
    drawText(Form("%s", string_tempcorr[flag_run_at_25_celcius]), 0.99, 0.915, true, kBlack, 0.03);
    
    // Save the map
    gCanvas_solo->SaveAs(Form("../plots/single_plots/mapped_tray_outliers%s/indexed_outliership_mod_%s%s.pdf",
                              string_tempcorr_short[flag_run_at_25_celcius],
                              string_testmode[i_cass],
                              string_tempcorr_short[flag_run_at_25_celcius]));
    
    delete map_tray_outliers_IV;
    delete map_tray_outliers_PS;
  }// End of robot/cassette mode loop
  return;
}// End of sipm_batch_summary_sheet::makeTrayMapOutliership
