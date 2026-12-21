#ifndef __SPSBINARYFILE_H__
#define __SPSBINARYFILE_H__


#include <fstream>
#include <iostream>
#include <string>
#include "bithelper.h"
#include <stdint.h>
using namespace SiPM;

#ifdef __CINT__
typedef unsigned int uint8_t;
typedef unsigned int uint32_t;
typedef unsigned int uint64_t;
#endif

class SPSBinaryFile {

 public:

  //!constructor -- read in the contents of filename into memory
  //this should be the path and filename for the DATA file,
  //we will infer the HEADER file from that input
  SPSBinaryFile(const char* filename, uint32_t startintegral, uint32_t stopintegral){
      
    //header file

    _file = new std::fstream(filename,std::ios::in | std::ios::binary);
    _version = ReadData<uint8_t>(_file);
    _dmmVoltage = ReadData<double>(_file);
    _temp = ReadData<double>(_file);
    _windowSize = ReadData<uint32_t>(_file);
    _windowNumber = ReadData<uint32_t>(_file);
    _nsamples = _windowSize*_windowNumber;
    _timestamp = ReadData<uint64_t>(_file);
    _sipmid = ReadData<uint32_t>(_file);
    _sipmData = new double[_nsamples];
    for(uint32_t i=0; i<_nsamples; i++){
      _sipmData[i] = ReadData<double>(_file);
    }
    _file->close();
    
    //get first middle and last windows
    _firstWindow = new double[_windowSize];
    _middleWindow = new double[_windowSize];
    _lastWindow = new double[_windowSize];   
    for(uint32_t i=0;i<_windowSize;i++){
      _firstWindow[i] = _sipmData[i];
      _middleWindow[i] = _sipmData[(_windowNumber/2)*_windowSize+i];
      _lastWindow[i] = _sipmData[(_windowNumber-1)*_windowSize+i];
      
    }
      

    //calculate pulse integrals
    _pulseData = new double[_windowNumber];
    for(uint32_t i=0;i<_windowNumber;i++){
      _pulseData[i] = 0;
      for(uint32_t j=startintegral;j<stopintegral;j++){
        _pulseData[i]+=_sipmData[i*_windowSize+j];
      }
    }

  }


  //! destructor
  virtual ~SPSBinaryFile(){
    delete _file;
    delete _sipmData;
    delete _pulseData;
  }


  //! get the number of digitized times samples
  uint32_t NSamples() const {
    return _nsamples;
  }

  //! get the number of pulses that this SiPM sees
  uint32_t NPulses() const {
    return _windowNumber;
  }

  
  //! get SPS tray average temperature
  double SPSTemperature() const {
    return _temp;
  }
  


  //! the array of SiPM data
  double* SipmData() const {
    return _sipmData;
  }

  //! the array of SiPM pulse integrals
  double* GetPulseIntegrals() const {
    return _pulseData;
  }
  
  //! Get window size
  uint32_t GetWindowSize() const {
    return _windowSize;
  }
  
  //! the array of first middle and last windows
  double* GetFirstWindow() const {
    return _firstWindow;
  }
  double* GetMiddleWindow() const {
    return _middleWindow;
  }
  double* GetLastWindow() const {
    return _lastWindow;
  }

  //! DMM voltage
  double GetVoltage() const {
    return _dmmVoltage;
  }
  
  //! SiPM ID
  uint32_t GetSiPMID() const {
    return _sipmid;
  }


  //! dump the contents of the file onto stdout
  void Print() const {
    printf("Version: %d",_version);
    std::cout<<"DMM voltage: "<<_dmmVoltage<<std::endl;
    std::cout<<"Temperature: "<<_temp<<std::endl;
    std::cout<<"There are "<<_windowNumber<<" windows with "<<_windowSize<<" samples in each"<<std::endl;
    std::cout<<"SiPM ID: "<<_sipmid<<std::endl;
    std::cout<<"Timestamp: "<<_timestamp<<std::endl;
    

  }

 private:
  std::fstream *_file;
  uint8_t _version;
  double* _pulseData;
  double* _firstWindow;
  double* _middleWindow;
  double* _lastWindow;
  double _dmmVoltage;
  double _temp;
  uint32_t _windowSize;
  uint32_t _windowNumber;
  uint32_t _nsamples;
  uint32_t _sipmid;
  uint64_t _timestamp;
  double* _sipmData;


};

#endif /* __SPSBINARYFILE_H__ */
