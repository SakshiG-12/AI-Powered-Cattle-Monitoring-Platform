import React, { useState, useEffect } from 'react';
import { 
  Users, 
  TrendingUp, 
  AlertTriangle, 
  Activity,
  Droplets,
  Heart,
  Thermometer,
  Upload,
  FileText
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

// Register Chart.js components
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

const Dashboard = () => {
  const [dashboardData, setDashboardData] = useState(null);
  const [loading, setLoading] = useState(true);
  const [predictions, setPredictions] = useState(null);
  const [diseaseAlerts, setDiseaseAlerts] = useState(null);

  useEffect(() => {
    fetchDashboardData();
    fetchPredictions();
    fetchDiseaseAlerts();
  }, []);

  const fetchDashboardData = async () => {
    try {
      const data = await apiService.getDashboardSummary();
      setDashboardData(data);
    } catch (error) {
      toast.error('Failed to fetch dashboard data');
      console.error('Dashboard data error:', error);
    } finally {
      setLoading(false);
    }
  };

  const fetchPredictions = async () => {
    try {
      const data = await apiService.getBulkYieldPredictions();
      setPredictions(data);
    } catch (error) {
      console.error('Predictions error:', error);
    }
  };

  const fetchDiseaseAlerts = async () => {
    try {
      const data = await apiService.getBulkDiseasePredictions();
      setDiseaseAlerts(data);
    } catch (error) {
      console.error('Disease alerts error:', error);
    }
  };

  const getAlertLevelColor = (level) => {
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

  const getAlertIcon = (level) => {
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

  // Chart data for milk production trend
  const milkTrendData = {
    labels: ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun'],
    datasets: [
      {
        label: 'Average Daily Yield (L)',
        data: [22, 24, 23, 26, 25, 27],
        borderColor: 'rgb(14, 165, 233)',
        backgroundColor: 'rgba(14, 165, 233, 0.1)',
        tension: 0.1,
      },
    ],
  };

  // Chart data for breed distribution
  const breedDistributionData = {
    labels: dashboardData?.breeds_distribution?.map(b => b.breed) || ['Holstein', 'Friesian', 'Jersey'],
    datasets: [
      {
        label: 'Number of Cattle',
        data: dashboardData?.breeds_distribution?.map(b => b.count) || [15, 12, 8],
        backgroundColor: [
          'rgba(14, 165, 233, 0.8)',
          'rgba(34, 197, 94, 0.8)',
          'rgba(245, 158, 11, 0.8)',
          'rgba(239, 68, 68, 0.8)',
          'rgba(139, 92, 246, 0.8)',
        ],
      },
    ],
  };

  const chartOptions = {
    responsive: true,
    plugins: {
      legend: {
        position: 'top',
      },
    },
    scales: {
      y: {
        beginAtZero: true,
      },
    },
  };

  if (loading) {
    return (
      <div className="flex items-center justify-center h-64">
        <div className="animate-spin rounded-full h-12 w-12 border-b-2 border-primary-600"></div>
      </div>
    );
  }

  return (
    <div className="space-y-6">
      {/* Header */}
      <div>
        <h1 className="text-2xl font-bold text-gray-900">Dashboard</h1>
        <p className="mt-1 text-sm text-gray-500">
          Overview of your cattle monitoring system
        </p>
      </div>

      {/* Stats Grid */}
      <div className="grid grid-cols-1 gap-5 sm:grid-cols-2 lg:grid-cols-4">
        {/* Total Cattle */}
        <div className="stat-card">
          <div className="flex items-center">
            <div className="flex-shrink-0">
              <Users className="h-8 w-8 text-primary-600" />
            </div>
            <div className="ml-5 w-0 flex-1">
              <dl>
                <dt className="stat-label">Total Cattle</dt>
                <dd className="stat-value">
                  {dashboardData?.cattle_summary?.total_cattle || 0}
                </dd>
              </dl>
            </div>
          </div>
        </div>

        {/* Active Cattle */}
        <div className="stat-card">
          <div className="flex items-center">
            <div className="flex-shrink-0">
              <Activity className="h-8 w-8 text-success-600" />
            </div>
            <div className="ml-5 w-0 flex-1">
              <dl>
                <dt className="stat-label">Active Cattle</dt>
                <dd className="stat-value">
                  {dashboardData?.cattle_summary?.active_cattle || 0}
                </dd>
              </dl>
            </div>
          </div>
        </div>

        {/* Daily Milk Production */}
        <div className="stat-card">
          <div className="flex items-center">
            <div className="flex-shrink-0">
              <Droplets className="h-8 w-8 text-blue-600" />
            </div>
            <div className="ml-5 w-0 flex-1">
              <dl>
                <dt className="stat-label">Avg Daily Milk (L)</dt>
                <dd className="stat-value">
                  {dashboardData?.milk_production?.average_daily_milk?.toFixed(1) || '0.0'}
                </dd>
              </dl>
            </div>
          </div>
        </div>

        {/* Health Alerts */}
        <div className="stat-card">
          <div className="flex items-center">
            <div className="flex-shrink-0">
              <Heart className="h-8 w-8 text-danger-600" />
            </div>
            <div className="ml-5 w-0 flex-1">
              <dl>
                <dt className="stat-label">Health Alerts</dt>
                <dd className="stat-value">
                  {dashboardData?.health_alerts?.disease_cases_7_days || 0}
                </dd>
              </dl>
            </div>
          </div>
        </div>
      </div>

      {/* Charts Section */}
      <div className="grid grid-cols-1 gap-6 lg:grid-cols-2">
        {/* Milk Production Trend */}
        <div className="card p-6">
          <h3 className="text-lg font-medium text-gray-900 mb-4">
            Milk Production Trend
          </h3>
          <div className="h-64">
            <Line data={milkTrendData} options={chartOptions} />
          </div>
        </div>

        {/* Breed Distribution */}
        <div className="card p-6">
          <h3 className="text-lg font-medium text-gray-900 mb-4">
            Breed Distribution
          </h3>
          <div className="h-64">
            <Bar data={breedDistributionData} options={chartOptions} />
          </div>
        </div>
      </div>

      {/* Alerts and Predictions */}
      <div className="grid grid-cols-1 gap-6 lg:grid-cols-2">
        {/* Recent Predictions */}
        <div className="card p-6">
          <h3 className="text-lg font-medium text-gray-900 mb-4">
            Recent Yield Predictions
          </h3>
          <div className="space-y-3">
            {predictions?.predictions?.slice(0, 5).map((prediction, index) => (
              <div key={index} className="flex items-center justify-between p-3 bg-gray-50 rounded-lg">
                <div>
                  <p className="text-sm font-medium text-gray-900">
                    {prediction.cattle_tag}
                  </p>
                  <p className="text-xs text-gray-500">
                    Next 7 days average
                  </p>
                </div>
                <div className="text-right">
                  <p className="text-sm font-medium text-primary-600">
                    {prediction.predictions[0]?.predicted_yield?.toFixed(1)}L
                  </p>
                  <p className="text-xs text-gray-500">
                    {prediction.predictions[0]?.confidence * 100}% confidence
                  </p>
                </div>
              </div>
            ))}
          </div>
        </div>

        {/* Disease Alerts */}
        <div className="card p-6">
          <h3 className="text-lg font-medium text-gray-900 mb-4">
            Disease Risk Alerts
          </h3>
          <div className="space-y-3">
            {diseaseAlerts?.disease_predictions?.slice(0, 5).map((alert, index) => {
              const highestRisk = Object.entries(alert.disease_risks)
                .filter(([disease]) => disease !== 'healthy')
                .sort(([,a], [,b]) => b.probability - a.probability)[0];
              
              if (!highestRisk || highestRisk[1].probability < 0.3) return null;
              
              return (
                <div key={index} className="flex items-center justify-between p-3 bg-gray-50 rounded-lg">
                  <div className="flex items-center">
                    {getAlertIcon(highestRisk[1].risk_level)}
                    <div className="ml-3">
                      <p className="text-sm font-medium text-gray-900">
                        {alert.cattle_tag}
                      </p>
                      <p className="text-xs text-gray-500">
                        {highestRisk[0].replace('_', ' ').toUpperCase()}
                      </p>
                    </div>
                  </div>
                  <div className={`px-2 py-1 rounded-full text-xs font-medium ${getAlertLevelColor(highestRisk[1].risk_level)}`}>
                    {highestRisk[1].risk_level}
                  </div>
                </div>
              );
            })}
          </div>
        </div>
      </div>

      {/* Quick Actions */}
      <div className="card p-6">
        <h3 className="text-lg font-medium text-gray-900 mb-4">
          Quick Actions
        </h3>
        <div className="grid grid-cols-1 gap-4 sm:grid-cols-2 lg:grid-cols-4">
          <button
            onClick={() => window.location.href = '/predictions'}
            className="btn-primary flex items-center justify-center"
          >
            <TrendingUp className="h-5 w-5 mr-2" />
            Run Predictions
          </button>
          <button
            onClick={() => window.location.href = '/cattle'}
            className="btn-secondary flex items-center justify-center"
          >
            <Users className="h-5 w-5 mr-2" />
            Manage Cattle
          </button>
          <button
            onClick={() => window.location.href = '/upload'}
            className="btn-success flex items-center justify-center"
          >
            <Upload className="h-5 w-5 mr-2" />
            Upload Data
          </button>
          <button
            onClick={() => window.location.href = '/reports'}
            className="btn-outline flex items-center justify-center"
          >
            <FileText className="h-5 w-5 mr-2" />
            Generate Reports
          </button>
        </div>
      </div>
    </div>
  );
};

export default Dashboard;
