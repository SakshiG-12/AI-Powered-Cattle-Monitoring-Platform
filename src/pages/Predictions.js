import React, { useState, useEffect } from 'react';
import { 
  TrendingUp, 
  AlertTriangle, 
  Activity,
  Calendar,
  Target,
  BarChart3,
  RefreshCw
} from 'lucide-react';
import { Line, Bar } from 'react-chartjs-2';
import {
  Chart as ChartJS,
  CategoryScale,
  LinearScale,
  PointElement,
  LineElement,
  BarElement,
  Title,
  Tooltip,
  Legend,
} from 'chart.js';
import apiService from '../services/apiService';
import toast from 'react-hot-toast';

ChartJS.register(
  CategoryScale,
  LinearScale,
  PointElement,
  LineElement,
  BarElement,
  Title,
  Tooltip,
  Legend
);

const Predictions = () => {
  const [yieldPredictions, setYieldPredictions] = useState(null);
  const [diseasePredictions, setDiseasePredictions] = useState(null);
  const [loading, setLoading] = useState(false);
  const [selectedCattle, setSelectedCattle] = useState(null);
  const [predictionDays, setPredictionDays] = useState(7);

  useEffect(() => {
    fetchAllPredictions();
  }, []);

  const fetchAllPredictions = async () => {
    setLoading(true);
    try {
      const [yieldData, diseaseData] = await Promise.all([
        apiService.getBulkYieldPredictions(predictionDays),
        apiService.getBulkDiseasePredictions()
      ]);
      
      setYieldPredictions(yieldData);
      setDiseasePredictions(diseaseData);
    } catch (error) {
      toast.error('Failed to fetch predictions');
      console.error('Predictions error:', error);
    } finally {
      setLoading(false);
    }
  };

  const runPredictionsForCattle = async (cattleId) => {
    try {
      setLoading(true);
      const [yieldData, diseaseData] = await Promise.all([
        apiService.predictMilkYield(cattleId, predictionDays),
        apiService.predictDiseaseRisk(cattleId)
      ]);
      
      // Update the specific cattle in the lists
      if (yieldData) {
        setYieldPredictions(prev => ({
          ...prev,
          predictions: prev.predictions.map(p => 
            p.cattle_id === cattleId ? yieldData : p
          )
        }));
      }
      
      if (diseaseData) {
        setDiseasePredictions(prev => ({
          ...prev,
          disease_predictions: prev.disease_predictions.map(p => 
            p.cattle_id === cattleId ? diseaseData : p
          )
        }));
      }
      
      toast.success('Predictions updated successfully');
    } catch (error) {
      toast.error('Failed to run predictions');
      console.error('Prediction error:', error);
    } finally {
      setLoading(false);
    }
  };

  const getRiskLevelColor = (level) => {
    switch (level.toLowerCase()) {
      case 'high':
        return 'text-danger-600 bg-danger-50';
      case 'medium':
        return 'text-warning-600 bg-warning-50';
      case 'low':
        return 'text-success-600 bg-success-50';
      default:
        return 'text-gray-600 bg-gray-50';
    }
  };

  const getRiskIcon = (level) => {
    switch (level.toLowerCase()) {
      case 'high':
        return <AlertTriangle className="h-5 w-5 text-danger-600" />;
      case 'medium':
        return <AlertTriangle className="h-5 w-5 text-warning-600" />;
      case 'low':
        return <Activity className="h-5 w-5 text-success-600" />;
      default:
        return <Activity className="h-5 w-5 text-gray-600" />;
    }
  };

  const formatDate = (dateString) => {
    return new Date(dateString).toLocaleDateString();
  };

  // Prepare chart data for yield predictions
  const prepareYieldChartData = (predictions) => {
    if (!predictions || predictions.length === 0) return null;

    const cattleData = {};
    
    predictions.forEach(prediction => {
      if (prediction.predictions && prediction.predictions.length > 0) {
        const cattleTag = prediction.cattle_tag;
        const data = prediction.predictions.map(p => ({
          day: p.day,
          yield: p.predicted_yield,
          date: p.date
        }));
        
        cattleData[cattleTag] = data;
      }
    });

    return cattleData;
  };

  const yieldChartData = yieldPredictions ? prepareYieldChartData(yieldPredictions.predictions) : null;

  if (loading && !yieldPredictions) {
    return (
      <div className="flex items-center justify-center h-64">
        <div className="animate-spin rounded-full h-12 w-12 border-b-2 border-primary-600"></div>
      </div>
    );
  }

  return (
    <div className="space-y-6">
      {/* Header */}
      <div className="flex justify-between items-center">
        <div>
          <h1 className="text-2xl font-bold text-gray-900">AI Predictions</h1>
          <p className="mt-1 text-sm text-gray-500">
            Milk yield forecasts and disease risk assessments
          </p>
        </div>
        <div className="flex items-center space-x-4">
          <select
            value={predictionDays}
            onChange={(e) => setPredictionDays(parseInt(e.target.value))}
            className="input w-32"
          >
            <option value={3}>3 days</option>
            <option value={7}>7 days</option>
            <option value={14}>14 days</option>
            <option value={30}>30 days</option>
          </select>
          <button
            onClick={fetchAllPredictions}
            disabled={loading}
            className="btn-primary flex items-center"
          >
            <RefreshCw className={`h-4 w-4 mr-2 ${loading ? 'animate-spin' : ''}`} />
            Refresh All
          </button>
        </div>
      </div>

      {/* Summary Cards */}
      <div className="grid grid-cols-1 gap-5 sm:grid-cols-3">
        <div className="stat-card">
          <div className="flex items-center">
            <div className="flex-shrink-0">
              <TrendingUp className="h-8 w-8 text-primary-600" />
            </div>
            <div className="ml-5 w-0 flex-1">
              <dl>
                <dt className="stat-label">Predictions Generated</dt>
                <dd className="stat-value">
                  {yieldPredictions?.successful_predictions || 0}
                </dd>
              </dl>
            </div>
          </div>
        </div>

        <div className="stat-card">
          <div className="flex items-center">
            <div className="flex-shrink-0">
              <AlertTriangle className="h-8 w-8 text-danger-600" />
            </div>
            <div className="ml-5 w-0 flex-1">
              <dl>
                <dt className="stat-label">High Risk Alerts</dt>
                <dd className="stat-value">
                  {diseasePredictions?.disease_predictions?.filter(p => 
                    Object.values(p.disease_risks).some(risk => 
                      risk.risk_level === 'High' && risk.probability > 0.6
                    )
                  ).length || 0}
                </dd>
              </dl>
            </div>
          </div>
        </div>

        <div className="stat-card">
          <div className="flex items-center">
            <div className="flex-shrink-0">
              <Target className="h-8 w-8 text-success-600" />
            </div>
            <div className="ml-5 w-0 flex-1">
              <dl>
                <dt className="stat-label">Avg Confidence</dt>
                <dd className="stat-value">
                  {yieldPredictions?.predictions?.length > 0 
                    ? Math.round(
                        yieldPredictions.predictions.reduce((acc, p) => 
                          acc + (p.predictions[0]?.confidence || 0), 0
                        ) / yieldPredictions.predictions.length * 100
                      )
                    : 0}%
                </dd>
              </dl>
            </div>
          </div>
        </div>
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        {/* Yield Predictions */}
        <div className="card p-6">
          <div className="flex justify-between items-center mb-4">
            <h3 className="text-lg font-medium text-gray-900">
              Milk Yield Predictions ({predictionDays} days)
            </h3>
            <BarChart3 className="h-5 w-5 text-gray-400" />
          </div>
          
          <div className="space-y-4">
            {yieldPredictions?.predictions?.map((prediction, index) => (
              <div key={index} className="border border-gray-200 rounded-lg p-4">
                <div className="flex justify-between items-start mb-3">
                  <div>
                    <h4 className="font-medium text-gray-900">{prediction.cattle_tag}</h4>
                    <p className="text-sm text-gray-500">
                      {prediction.predictions.length} predictions
                    </p>
                  </div>
                  <div className="text-right">
                    <p className="text-lg font-semibold text-primary-600">
                      {prediction.predictions[0]?.predicted_yield?.toFixed(1)}L
                    </p>
                    <p className="text-xs text-gray-500">
                      {Math.round(prediction.predictions[0]?.confidence * 100)}% confidence
                    </p>
                  </div>
                </div>
                
                {/* Mini chart for this cattle */}
                <div className="h-20">
                  <Line
                    data={{
                      labels: prediction.predictions.map(p => `Day ${p.day}`),
                      datasets: [{
                        label: 'Predicted Yield',
                        data: prediction.predictions.map(p => p.predicted_yield),
                        borderColor: 'rgb(14, 165, 233)',
                        backgroundColor: 'rgba(14, 165, 233, 0.1)',
                        tension: 0.1,
                        pointRadius: 3,
                      }],
                    }}
                    options={{
                      responsive: true,
                      maintainAspectRatio: false,
                      plugins: {
                        legend: { display: false },
                      },
                      scales: {
                        x: { display: false },
                        y: { 
                          display: false,
                          beginAtZero: true,
                        },
                      },
                    }}
                  />
                </div>
              </div>
            ))}
          </div>
        </div>

        {/* Disease Risk Predictions */}
        <div className="card p-6">
          <div className="flex justify-between items-center mb-4">
            <h3 className="text-lg font-medium text-gray-900">
              Disease Risk Assessment
            </h3>
            <AlertTriangle className="h-5 w-5 text-gray-400" />
          </div>
          
          <div className="space-y-4">
            {diseasePredictions?.disease_predictions?.map((prediction, index) => {
              // Find the highest risk disease
              const highestRisk = Object.entries(prediction.disease_risks)
                .filter(([disease]) => disease !== 'healthy')
                .sort(([,a], [,b]) => b.probability - a.probability)[0];
              
              if (!highestRisk || highestRisk[1].probability < 0.3) {
                return (
                  <div key={index} className="border border-gray-200 rounded-lg p-4">
                    <div className="flex items-center justify-between">
                      <div>
                        <h4 className="font-medium text-gray-900">{prediction.cattle_tag}</h4>
                        <p className="text-sm text-success-600">Healthy</p>
                      </div>
                      <Activity className="h-8 w-8 text-success-600" />
                    </div>
                  </div>
                );
              }
              
              return (
                <div key={index} className="border border-gray-200 rounded-lg p-4">
                  <div className="flex items-center justify-between mb-3">
                    <div>
                      <h4 className="font-medium text-gray-900">{prediction.cattle_tag}</h4>
                      <p className="text-sm text-gray-500">
                        Risk: {highestRisk[0].replace('_', ' ').toUpperCase()}
                      </p>
                    </div>
                    <div className="flex items-center space-x-2">
                      {getRiskIcon(highestRisk[1].risk_level)}
                      <span className={`px-2 py-1 rounded-full text-xs font-medium ${getRiskLevelColor(highestRisk[1].risk_level)}`}>
                        {highestRisk[1].risk_level}
                      </span>
                    </div>
                  </div>
                  
                  <div className="mb-3">
                    <div className="flex justify-between text-sm mb-1">
                      <span>Probability</span>
                      <span>{Math.round(highestRisk[1].probability * 100)}%</span>
                    </div>
                    <div className="w-full bg-gray-200 rounded-full h-2">
                      <div 
                        className={`h-2 rounded-full ${
                          highestRisk[1].risk_level === 'High' ? 'bg-danger-500' :
                          highestRisk[1].risk_level === 'Medium' ? 'bg-warning-500' : 'bg-success-500'
                        }`}
                        style={{ width: `${highestRisk[1].probability * 100}%` }}
                      ></div>
                    </div>
                  </div>
                  
                  {prediction.recommendations && prediction.recommendations.length > 0 && (
                    <div className="text-xs text-gray-600">
                      <strong>Recommendation:</strong> {prediction.recommendations[0]}
                    </div>
                  )}
                </div>
              );
            })}
          </div>
        </div>
      </div>

      {/* Detailed Yield Predictions Chart */}
      {yieldChartData && Object.keys(yieldChartData).length > 0 && (
        <div className="card p-6">
          <h3 className="text-lg font-medium text-gray-900 mb-4">
            Yield Predictions Overview
          </h3>
          <div className="h-64">
            <Line
              data={{
                labels: Array.from({length: predictionDays}, (_, i) => `Day ${i + 1}`),
                datasets: Object.entries(yieldChartData).slice(0, 5).map(([cattleTag, data], index) => ({
                  label: cattleTag,
                  data: data.map(d => d.yield),
                  borderColor: [
                    'rgb(14, 165, 233)',
                    'rgb(34, 197, 94)',
                    'rgb(245, 158, 11)',
                    'rgb(239, 68, 68)',
                    'rgb(139, 92, 246)',
                  ][index % 5],
                  backgroundColor: [
                    'rgba(14, 165, 233, 0.1)',
                    'rgba(34, 197, 94, 0.1)',
                    'rgba(245, 158, 11, 0.1)',
                    'rgba(239, 68, 68, 0.1)',
                    'rgba(139, 92, 246, 0.1)',
                  ][index % 5],
                  tension: 0.1,
                })),
              }}
              options={{
                responsive: true,
                maintainAspectRatio: false,
                plugins: {
                  legend: {
                    position: 'top',
                  },
                },
                scales: {
                  y: {
                    beginAtZero: true,
                    title: {
                      display: true,
                      text: 'Milk Yield (Liters)',
                    },
                  },
                  x: {
                    title: {
                      display: true,
                      text: 'Prediction Days',
                    },
                  },
                },
              }}
            />
          </div>
        </div>
      )}

      {/* Actions */}
      <div className="card p-6">
        <h3 className="text-lg font-medium text-gray-900 mb-4">
          Prediction Actions
        </h3>
        <div className="grid grid-cols-1 gap-4 sm:grid-cols-3">
          <button
            onClick={fetchAllPredictions}
            disabled={loading}
            className="btn-primary flex items-center justify-center"
          >
            <RefreshCw className={`h-4 w-4 mr-2 ${loading ? 'animate-spin' : ''}`} />
            Refresh All Predictions
          </button>
          <button
            onClick={() => window.location.href = '/cattle'}
            className="btn-secondary flex items-center justify-center"
          >
            <Target className="h-4 w-4 mr-2" />
            Select Specific Cattle
          </button>
          <button
            onClick={() => window.location.href = '/reports'}
            className="btn-outline flex items-center justify-center"
          >
            <BarChart3 className="h-4 w-4 mr-2" />
            Generate Report
          </button>
        </div>
      </div>
    </div>
  );
};

export default Predictions;
