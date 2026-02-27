import React, { useState } from 'react';
import { 
  Upload, 
  FileText, 
  CheckCircle, 
  AlertCircle,
  Download,
  Database,
  X
} from 'lucide-react';
import apiService from '../services/apiService';
import toast from 'react-hot-toast';

const DataUpload = () => {
  const [uploading, setUploading] = useState({});
  const [uploadResults, setUploadResults] = useState({});
  const [dragActive, setDragActive] = useState({});

  const uploadTypes = [
    {
      id: 'cattle',
      name: 'Cattle Master Data',
      description: 'Upload cattle basic information (tag_id, breed, birth_date, weight, gender)',
      endpoint: apiService.uploadCattleData,
      requiredFields: ['tag_id', 'breed', 'birth_date', 'weight', 'gender'],
      sampleFile: 'cattle_sample.csv'
    },
    {
      id: 'milk',
      name: 'Milk Production Data',
      description: 'Upload daily milk production records',
      endpoint: apiService.uploadMilkData,
      requiredFields: ['tag_id', 'record_date', 'morning_yield', 'evening_yield'],
      sampleFile: 'milk_sample.csv'
    },
    {
      id: 'feed',
      name: 'Feed & Nutrition Data',
      description: 'Upload feed consumption and nutrition records',
      endpoint: apiService.uploadFeedData,
      requiredFields: ['tag_id', 'record_date', 'feed_type', 'quantity_kg'],
      sampleFile: 'feed_sample.csv'
    },
    {
      id: 'activity',
      name: 'Activity & Behavior Data',
      description: 'Upload cattle activity and behavior records',
      endpoint: apiService.uploadActivityData,
      requiredFields: ['tag_id', 'record_date'],
      sampleFile: 'activity_sample.csv'
    },
    {
      id: 'health',
      name: 'Health Records Data',
      description: 'Upload veterinary and health records',
      endpoint: apiService.uploadHealthData,
      requiredFields: ['tag_id', 'record_date'],
      sampleFile: 'health_sample.csv'
    }
  ];

  const handleFileUpload = async (type, file) => {
    if (!file) return;

    // Validate file type
    const allowedTypes = ['.csv', '.xlsx', '.xls'];
    const fileExtension = file.name.toLowerCase().substring(file.name.lastIndexOf('.'));
    
    if (!allowedTypes.includes(fileExtension)) {
      toast.error('Please upload a CSV or Excel file');
      return;
    }

    // Validate file size (10MB limit)
    if (file.size > 10 * 1024 * 1024) {
      toast.error('File size must be less than 10MB');
      return;
    }

    setUploading(prev => ({ ...prev, [type]: true }));
    setUploadResults(prev => ({ ...prev, [type]: null }));

    try {
      const uploadType = uploadTypes.find(t => t.id === type);
      const result = await uploadType.endpoint(file);
      
      setUploadResults(prev => ({ 
        ...prev, 
        [type]: { 
          success: true, 
          message: result.message,
          details: result
        }
      }));
      
      toast.success(`${uploadType.name} uploaded successfully!`);
    } catch (error) {
      const errorMessage = apiService.handleError(error);
      setUploadResults(prev => ({ 
        ...prev, 
        [type]: { 
          success: false, 
          message: errorMessage 
        }
      }));
      toast.error(`Upload failed: ${errorMessage}`);
    } finally {
      setUploading(prev => ({ ...prev, [type]: false }));
    }
  };

  const handleDrop = (e, type) => {
    e.preventDefault();
    setDragActive(prev => ({ ...prev, [type]: false }));
    
    const files = e.dataTransfer.files;
    if (files.length > 0) {
      handleFileUpload(type, files[0]);
    }
  };

  const handleDragOver = (e, type) => {
    e.preventDefault();
    setDragActive(prev => ({ ...prev, [type]: true }));
  };

  const handleDragLeave = (e, type) => {
    e.preventDefault();
    setDragActive(prev => ({ ...prev, [type]: false }));
  };

  const handleFileInputChange = (e, type) => {
    const file = e.target.files[0];
    if (file) {
      handleFileUpload(type, file);
    }
  };

  const generateSampleData = (type) => {
    const uploadType = uploadTypes.find(t => t.id === type);
    if (!uploadType) return;

    // Generate sample CSV content based on type
    let csvContent = '';
    
    switch (type) {
      case 'cattle':
        csvContent = 'tag_id,breed,birth_date,weight,gender\nCT1001,Holstein,2020-01-15,650,female\nCT1002,Friesian,2019-06-20,580,female\nCT1003,Jersey,2021-03-10,420,female';
        break;
      case 'milk':
        csvContent = 'tag_id,record_date,morning_yield,evening_yield,lactation_stage,parity\nCT1001,2024-01-01,12.5,10.2,mid,2\nCT1002,2024-01-01,15.0,12.8,early,1\nCT1003,2024-01-01,8.5,7.2,late,3';
        break;
      case 'feed':
        csvContent = 'tag_id,record_date,feed_type,quantity_kg,feeding_time,supplements,water_intake_liters\nCT1001,2024-01-01,Grass Hay,12,morning,,35\nCT1002,2024-01-01,Mixed Feed,6,afternoon,Calcium,40\nCT1003,2024-01-01,Alfalfa,10,evening,Vitamin A,30';
        break;
      case 'activity':
        csvContent = 'tag_id,record_date,walking_distance_km,grazing_duration_hours,rumination_time_hours,resting_time_hours,activity_level\nCT1001,2024-01-01,5.2,6.5,8.2,9.3,high\nCT1002,2024-01-01,3.8,5.0,7.5,11.5,medium\nCT1003,2024-01-01,2.5,4.2,6.8,13.0,low';
        break;
      case 'health':
        csvContent = 'tag_id,record_date,body_temperature,heart_rate,vaccination_status,disease_diagnosed,treatment_given,veterinarian_notes\nCT1001,2024-01-01,38.5,70,Up to date,,,Healthy\nCT1002,2024-01-01,39.2,85,Recently vaccinated,mastitis,Antibiotic treatment,Udder inflammation observed\nCT1003,2024-01-01,38.8,75,Up to date,,,Healthy';
        break;
      default:
        return;
    }

    // Create and download the file
    const blob = new Blob([csvContent], { type: 'text/csv' });
    const url = window.URL.createObjectURL(blob);
    const a = document.createElement('a');
    a.href = url;
    a.download = uploadType.sampleFile;
    document.body.appendChild(a);
    a.click();
    document.body.removeChild(a);
    window.URL.revokeObjectURL(url);
    
    toast.success(`Sample ${uploadType.name} file downloaded!`);
  };

  return (
    <div className="space-y-6">
      {/* Header */}
      <div>
        <h1 className="text-2xl font-bold text-gray-900">Data Upload</h1>
        <p className="mt-1 text-sm text-gray-500">
          Upload your cattle monitoring data in CSV or Excel format
        </p>
      </div>

      {/* Upload Instructions */}
      <div className="card p-6 bg-primary-50 border-primary-200">
        <div className="flex items-start">
          <Database className="h-6 w-6 text-primary-600 mt-1 mr-3" />
          <div>
            <h3 className="text-lg font-medium text-primary-900">Upload Instructions</h3>
            <ul className="mt-2 text-sm text-primary-700 space-y-1">
              <li>• Supported formats: CSV, XLSX, XLS</li>
              <li>• Maximum file size: 10MB</li>
              <li>• Download sample files to understand the required format</li>
              <li>• Ensure all required columns are present in your data</li>
              <li>• Dates should be in YYYY-MM-DD format</li>
            </ul>
          </div>
        </div>
      </div>

      {/* Upload Sections */}
      <div className="grid grid-cols-1 gap-6">
        {uploadTypes.map((uploadType) => (
          <div key={uploadType.id} className="card p-6">
            <div className="flex items-center justify-between mb-4">
              <div>
                <h3 className="text-lg font-medium text-gray-900">
                  {uploadType.name}
                </h3>
                <p className="text-sm text-gray-500 mt-1">
                  {uploadType.description}
                </p>
              </div>
              <div className="flex items-center space-x-2">
                <button
                  onClick={() => generateSampleData(uploadType.id)}
                  className="btn-outline flex items-center text-sm"
                >
                  <Download className="h-4 w-4 mr-1" />
                  Sample
                </button>
              </div>
            </div>

            {/* Required Fields */}
            <div className="mb-4">
              <h4 className="text-sm font-medium text-gray-700 mb-2">Required Fields:</h4>
              <div className="flex flex-wrap gap-2">
                {uploadType.requiredFields.map((field) => (
                  <span
                    key={field}
                    className="inline-flex items-center px-2 py-1 rounded-md text-xs font-medium bg-gray-100 text-gray-800"
                  >
                    {field}
                  </span>
                ))}
              </div>
            </div>

            {/* Upload Area */}
            <div
              className={`relative border-2 border-dashed rounded-lg p-6 text-center transition-colors ${
                dragActive[uploadType.id]
                  ? 'border-primary-400 bg-primary-50'
                  : 'border-gray-300 hover:border-gray-400'
              }`}
              onDrop={(e) => handleDrop(e, uploadType.id)}
              onDragOver={(e) => handleDragOver(e, uploadType.id)}
              onDragLeave={(e) => handleDragLeave(e, uploadType.id)}
            >
              <input
                type="file"
                accept=".csv,.xlsx,.xls"
                onChange={(e) => handleFileInputChange(e, uploadType.id)}
                className="absolute inset-0 w-full h-full opacity-0 cursor-pointer"
                disabled={uploading[uploadType.id]}
              />
              
              {uploading[uploadType.id] ? (
                <div className="flex flex-col items-center">
                  <div className="animate-spin rounded-full h-8 w-8 border-b-2 border-primary-600 mb-2"></div>
                  <p className="text-sm text-gray-600">Uploading...</p>
                </div>
              ) : (
                <div className="flex flex-col items-center">
                  <Upload className="h-8 w-8 text-gray-400 mb-2" />
                  <p className="text-sm text-gray-600">
                    Drag and drop your file here, or click to browse
                  </p>
                  <p className="text-xs text-gray-500 mt-1">
                    CSV, XLSX, XLS files up to 10MB
                  </p>
                </div>
              )}
            </div>

            {/* Upload Results */}
            {uploadResults[uploadType.id] && (
              <div className="mt-4">
                {uploadResults[uploadType.id].success ? (
                  <div className="flex items-center p-3 bg-success-50 border border-success-200 rounded-md">
                    <CheckCircle className="h-5 w-5 text-success-600 mr-3" />
                    <div>
                      <p className="text-sm font-medium text-success-800">
                        {uploadResults[uploadType.id].message}
                      </p>
                      {uploadResults[uploadType.id].details && (
                        <p className="text-xs text-success-600 mt-1">
                          Total records: {uploadResults[uploadType.id].details.total_records}
                        </p>
                      )}
                    </div>
                  </div>
                ) : (
                  <div className="flex items-center p-3 bg-danger-50 border border-danger-200 rounded-md">
                    <AlertCircle className="h-5 w-5 text-danger-600 mr-3" />
                    <div>
                      <p className="text-sm font-medium text-danger-800">
                        {uploadResults[uploadType.id].message}
                      </p>
                    </div>
                  </div>
                )}
              </div>
            )}
          </div>
        ))}
      </div>

      {/* Bulk Upload Actions */}
      <div className="card p-6">
        <h3 className="text-lg font-medium text-gray-900 mb-4">
          Bulk Upload Actions
        </h3>
        <div className="grid grid-cols-1 gap-4 sm:grid-cols-2">
          <button
            onClick={() => {
              uploadTypes.forEach(type => generateSampleData(type.id));
            }}
            className="btn-outline flex items-center justify-center"
          >
            <Download className="h-4 w-4 mr-2" />
            Download All Sample Files
          </button>
          <button
            onClick={() => {
              setUploadResults({});
              toast.success('Upload history cleared');
            }}
            className="btn-secondary flex items-center justify-center"
          >
            <X className="h-4 w-4 mr-2" />
            Clear Upload History
          </button>
        </div>
      </div>

      {/* Data Management Tips */}
      <div className="card p-6 bg-gray-50">
        <h3 className="text-lg font-medium text-gray-900 mb-4">
          Data Management Tips
        </h3>
        <div className="grid grid-cols-1 md:grid-cols-2 gap-4 text-sm text-gray-600">
          <div>
            <h4 className="font-medium text-gray-900 mb-2">Data Quality</h4>
            <ul className="space-y-1">
              <li>• Ensure consistent date formats</li>
              <li>• Use standard breed names</li>
              <li>• Include all required fields</li>
              <li>• Validate numeric values</li>
            </ul>
          </div>
          <div>
            <h4 className="font-medium text-gray-900 mb-2">Best Practices</h4>
            <ul className="space-y-1">
              <li>• Upload data regularly for better predictions</li>
              <li>• Keep historical records for trend analysis</li>
              <li>• Use consistent tag IDs across all data</li>
              <li>• Backup your data before uploading</li>
            </ul>
          </div>
        </div>
      </div>
    </div>
  );
};

export default DataUpload;
