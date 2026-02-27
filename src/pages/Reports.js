import React, { useState, useEffect } from 'react';
import { 
  FileText, 
  Download, 
  Calendar,
  BarChart3,
  TrendingUp,
  AlertTriangle,
  Users,
  Droplets,
  Filter,
  RefreshCw
} from 'lucide-react';
import { Line, Bar, Pie } from 'react-chartjs-2';
import {
  Chart as ChartJS,
  CategoryScale,
  LinearScale,
  PointElement,
  LineElement,
  BarElement,
  ArcElement,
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
  ArcElement,
  Title,
  Tooltip,
  Legend
);

const Reports = () => {
  const [reportType, setReportType] = useState('summary');
  const [dateRange, setDateRange] = useState('30');
  const [cattleFilter, setCattleFilter] = useState('all');
  const [generating, setGenerating] = useState(false);
  const [reportData, setReportData] = useState(null);
  const [cattleList, setCattleList] = useState([]);

  const reportTypes = [
    { id: 'summary', name: 'Farm Summary', icon: BarChart3 },
    { id: 'milk', name: 'Milk Production', icon: Droplets },
    { id: 'health', name: 'Health Analysis', icon: AlertTriangle },
    { id: 'predictions', name: 'Predictions Report', icon: TrendingUp },
    { id: 'cattle', name: 'Individual Cattle', icon: Users },
  ];

  useEffect(() => {
    fetchCattleList();
  }, []);

  const fetchCattleList = async () => {
    try {
      const data = await apiService.getCattleList();
      setCattleList(data.cattle || []);
    } catch (error) {
      console.error('Failed to fetch cattle list:', error);
    }
  };

  const generateReport = async () => {
    setGenerating(true);
    try {
      // Simulate report generation (in real app, this would call the API)
      await new Promise(resolve => setTimeout(resolve, 2000));
      
      // Generate mock report data based on report type
      const mockData = generateMockReportData(reportType, dateRange, cattleFilter);
      setReportData(mockData);
      
      toast.success('Report generated successfully!');
    } catch (error) {
      toast.error('Failed to generate report');
    } finally {
      setGenerating(false);
    }
  };

  const generateMockReportData = (type, days, filter) => {
    const daysInt = parseInt(days);
    
    switch (type) {
      case 'summary':
        return {
          type: 'summary',
          period: `${days} days`,
          totalCattle: cattleList.length,
          totalMilk: Math.round(Math.random() * 1000 + 500),
          avgDailyYield: Math.round((Math.random() * 20 + 15) * 10) / 10,
          healthAlerts: Math.floor(Math.random() * 5),
          topPerformer: cattleList[0]?.tag_id || 'CT1001',
          breedDistribution: [
            { breed: 'Holstein', count: Math.floor(cattleList.length * 0.4) },
            { breed: 'Friesian', count: Math.floor(cattleList.length * 0.3) },
            { breed: 'Jersey', count: Math.floor(cattleList.length * 0.2) },
            { breed: 'Others', count: Math.floor(cattleList.length * 0.1) },
          ]
        };
      
      case 'milk':
        return {
          type: 'milk',
          period: `${days} days`,
          totalProduction: Math.round(Math.random() * 2000 + 1000),
          avgDailyProduction: Math.round((Math.random() * 50 + 30) * 10) / 10,
          peakProduction: Math.round((Math.random() * 70 + 40) * 10) / 10,
          lowProduction: Math.round((Math.random() * 20 + 5) * 10) / 10,
          trend: 'increasing',
          dailyData: Array.from({length: daysInt}, (_, i) => ({
            date: new Date(Date.now() - (daysInt - i - 1) * 24 * 60 * 60 * 1000).toISOString().split('T')[0],
            yield: Math.round((Math.random() * 10 + 20) * 10) / 10
          }))
        };
      
      case 'health':
        return {
          type: 'health',
          period: `${days} days`,
          totalHealthChecks: Math.floor(Math.random() * 50 + 20),
          diseaseCases: Math.floor(Math.random() * 10 + 2),
          healthyCattle: Math.floor(cattleList.length * 0.85),
          commonDiseases: [
            { disease: 'Mastitis', cases: Math.floor(Math.random() * 5 + 1) },
            { disease: 'Digestive Issues', cases: Math.floor(Math.random() * 3 + 1) },
            { disease: 'Respiratory', cases: Math.floor(Math.random() * 2 + 1) },
          ],
          vaccinationCoverage: Math.round((Math.random() * 20 + 75) * 10) / 10
        };
      
      case 'predictions':
        return {
          type: 'predictions',
          period: `${days} days`,
          predictionsGenerated: cattleList.length,
          avgConfidence: Math.round((Math.random() * 20 + 70) * 10) / 10,
          highRiskAlerts: Math.floor(Math.random() * 5 + 1),
          predictedYieldIncrease: Math.round((Math.random() * 10 + 5) * 10) / 10,
          accuracy: Math.round((Math.random() * 15 + 80) * 10) / 10
        };
      
      case 'cattle':
        const selectedCattle = cattleFilter === 'all' ? cattleList[0] : 
                              cattleList.find(c => c.id.toString() === cattleFilter);
        return {
          type: 'cattle',
          cattle: selectedCattle || cattleList[0],
          period: `${days} days`,
          totalMilk: Math.round(Math.random() * 200 + 100),
          avgDailyYield: Math.round((Math.random() * 15 + 10) * 10) / 10,
          healthScore: Math.round((Math.random() * 20 + 75) * 10) / 10,
          activityLevel: ['High', 'Medium', 'Low'][Math.floor(Math.random() * 3)],
          recentAlerts: Math.floor(Math.random() * 3),
          dailyData: Array.from({length: daysInt}, (_, i) => ({
            date: new Date(Date.now() - (daysInt - i - 1) * 24 * 60 * 60 * 1000).toISOString().split('T')[0],
            yield: Math.round((Math.random() * 10 + 15) * 10) / 10,
            health: ['Good', 'Fair', 'Poor'][Math.floor(Math.random() * 3)]
          }))
        };
      
      default:
        return null;
    }
  };

  const downloadReport = () => {
    if (!reportData) return;
    
    // Generate CSV content based on report type
    let csvContent = '';
    const timestamp = new Date().toISOString().split('T')[0];
    
    switch (reportData.type) {
      case 'summary':
        csvContent = `Farm Summary Report - ${timestamp}\n`;
        csvContent += `Period,${reportData.period}\n`;
        csvContent += `Total Cattle,${reportData.totalCattle}\n`;
        csvContent += `Total Milk Production,${reportData.totalMilk}L\n`;
        csvContent += `Average Daily Yield,${reportData.avgDailyYield}L\n`;
        csvContent += `Health Alerts,${reportData.healthAlerts}\n`;
        csvContent += `Top Performer,${reportData.topPerformer}\n\n`;
        csvContent += `Breed Distribution\n`;
        csvContent += `Breed,Count\n`;
        reportData.breedDistribution.forEach(b => {
          csvContent += `${b.breed},${b.count}\n`;
        });
        break;
      
      case 'milk':
        csvContent = `Milk Production Report - ${timestamp}\n`;
        csvContent += `Period,${reportData.period}\n`;
        csvContent += `Total Production,${reportData.totalProduction}L\n`;
        csvContent += `Average Daily Production,${reportData.avgDailyProduction}L\n`;
        csvContent += `Peak Production,${reportData.peakProduction}L\n`;
        csvContent += `Low Production,${reportData.lowProduction}L\n`;
        csvContent += `Trend,${reportData.trend}\n\n`;
        csvContent += `Daily Production\n`;
        csvContent += `Date,Yield (L)\n`;
        reportData.dailyData.forEach(d => {
          csvContent += `${d.date},${d.yield}\n`;
        });
        break;
      
      default:
        csvContent = `Report - ${timestamp}\n`;
        csvContent += JSON.stringify(reportData, null, 2);
    }
    
    // Download the file
    const blob = new Blob([csvContent], { type: 'text/csv' });
    const url = window.URL.createObjectURL(blob);
    const a = document.createElement('a');
    a.href = url;
    a.download = `${reportData.type}_report_${timestamp}.csv`;
    document.body.appendChild(a);
    a.click();
    document.body.removeChild(a);
    window.URL.revokeObjectURL(url);
    
    toast.success('Report downloaded successfully!');
  };

  const renderReportContent = () => {
    if (!reportData) return null;

    switch (reportData.type) {
      case 'summary':
        return (
          <div className="space-y-6">
            {/* Summary Stats */}
            <div className="grid grid-cols-1 gap-5 sm:grid-cols-2 lg:grid-cols-4">
              <div className="stat-card">
                <div className="flex items-center">
                  <Users className="h-8 w-8 text-primary-600" />
                  <div className="ml-5">
                    <dt className="stat-label">Total Cattle</dt>
                    <dd className="stat-value">{reportData.totalCattle}</dd>
                  </div>
                </div>
              </div>
              <div className="stat-card">
                <div className="flex items-center">
                  <Droplets className="h-8 w-8 text-blue-600" />
                  <div className="ml-5">
                    <dt className="stat-label">Total Milk (L)</dt>
                    <dd className="stat-value">{reportData.totalMilk}</dd>
                  </div>
                </div>
              </div>
              <div className="stat-card">
                <div className="flex items-center">
                  <TrendingUp className="h-8 w-8 text-success-600" />
                  <div className="ml-5">
                    <dt className="stat-label">Avg Daily Yield</dt>
                    <dd className="stat-value">{reportData.avgDailyYield}L</dd>
                  </div>
                </div>
              </div>
              <div className="stat-card">
                <div className="flex items-center">
                  <AlertTriangle className="h-8 w-8 text-danger-600" />
                  <div className="ml-5">
                    <dt className="stat-label">Health Alerts</dt>
                    <dd className="stat-value">{reportData.healthAlerts}</dd>
                  </div>
                </div>
              </div>
            </div>

            {/* Breed Distribution Chart */}
            <div className="card p-6">
              <h3 className="text-lg font-medium text-gray-900 mb-4">Breed Distribution</h3>
              <div className="h-64">
                <Pie
                  data={{
                    labels: reportData.breedDistribution.map(b => b.breed),
                    datasets: [{
                      data: reportData.breedDistribution.map(b => b.count),
                      backgroundColor: [
                        'rgba(14, 165, 233, 0.8)',
                        'rgba(34, 197, 94, 0.8)',
                        'rgba(245, 158, 11, 0.8)',
                        'rgba(239, 68, 68, 0.8)',
                      ],
                    }],
                  }}
                  options={{
                    responsive: true,
                    maintainAspectRatio: false,
                    plugins: {
                      legend: {
                        position: 'bottom',
                      },
                    },
                  }}
                />
              </div>
            </div>
          </div>
        );

      case 'milk':
        return (
          <div className="space-y-6">
            {/* Milk Production Stats */}
            <div className="grid grid-cols-1 gap-5 sm:grid-cols-3">
              <div className="stat-card">
                <dt className="stat-label">Total Production</dt>
                <dd className="stat-value">{reportData.totalProduction}L</dd>
              </div>
              <div className="stat-card">
                <dt className="stat-label">Average Daily</dt>
                <dd className="stat-value">{reportData.avgDailyProduction}L</dd>
              </div>
              <div className="stat-card">
                <dt className="stat-label">Peak Production</dt>
                <dd className="stat-value">{reportData.peakProduction}L</dd>
              </div>
            </div>

            {/* Daily Production Chart */}
            <div className="card p-6">
              <h3 className="text-lg font-medium text-gray-900 mb-4">Daily Milk Production Trend</h3>
              <div className="h-64">
                <Line
                  data={{
                    labels: reportData.dailyData.map(d => new Date(d.date).toLocaleDateString()),
                    datasets: [{
                      label: 'Daily Yield (L)',
                      data: reportData.dailyData.map(d => d.yield),
                      borderColor: 'rgb(14, 165, 233)',
                      backgroundColor: 'rgba(14, 165, 233, 0.1)',
                      tension: 0.1,
                    }],
                  }}
                  options={{
                    responsive: true,
                    maintainAspectRatio: false,
                    scales: {
                      y: {
                        beginAtZero: true,
                      },
                    },
                  }}
                />
              </div>
            </div>
          </div>
        );

      case 'cattle':
        return (
          <div className="space-y-6">
            {/* Cattle Info */}
            <div className="card p-6">
              <h3 className="text-lg font-medium text-gray-900 mb-4">
                Individual Cattle Report: {reportData.cattle?.tag_id}
              </h3>
              <div className="grid grid-cols-1 gap-5 sm:grid-cols-3">
                <div className="stat-card">
                  <dt className="stat-label">Total Milk ({reportData.period})</dt>
                  <dd className="stat-value">{reportData.totalMilk}L</dd>
                </div>
                <div className="stat-card">
                  <dt className="stat-label">Avg Daily Yield</dt>
                  <dd className="stat-value">{reportData.avgDailyYield}L</dd>
                </div>
                <div className="stat-card">
                  <dt className="stat-label">Health Score</dt>
                  <dd className="stat-value">{reportData.healthScore}%</dd>
                </div>
              </div>
            </div>

            {/* Daily Performance Chart */}
            <div className="card p-6">
              <h3 className="text-lg font-medium text-gray-900 mb-4">Daily Performance</h3>
              <div className="h-64">
                <Line
                  data={{
                    labels: reportData.dailyData.map(d => new Date(d.date).toLocaleDateString()),
                    datasets: [{
                      label: 'Daily Yield (L)',
                      data: reportData.dailyData.map(d => d.yield),
                      borderColor: 'rgb(14, 165, 233)',
                      backgroundColor: 'rgba(14, 165, 233, 0.1)',
                      tension: 0.1,
                    }],
                  }}
                  options={{
                    responsive: true,
                    maintainAspectRatio: false,
                    scales: {
                      y: {
                        beginAtZero: true,
                      },
                    },
                  }}
                />
              </div>
            </div>
          </div>
        );

      default:
        return (
          <div className="card p-6">
            <pre className="text-sm text-gray-600">
              {JSON.stringify(reportData, null, 2)}
            </pre>
          </div>
        );
    }
  };

  return (
    <div className="space-y-6">
      {/* Header */}
      <div>
        <h1 className="text-2xl font-bold text-gray-900">Reports</h1>
        <p className="mt-1 text-sm text-gray-500">
          Generate and download comprehensive reports for your cattle monitoring data
        </p>
      </div>

      {/* Report Configuration */}
      <div className="card p-6">
        <h3 className="text-lg font-medium text-gray-900 mb-4">Report Configuration</h3>
        <div className="grid grid-cols-1 gap-4 sm:grid-cols-2 lg:grid-cols-4">
          <div>
            <label className="label">Report Type</label>
            <select
              value={reportType}
              onChange={(e) => setReportType(e.target.value)}
              className="input"
            >
              {reportTypes.map(type => {
                const Icon = type.icon;
                return (
                  <option key={type.id} value={type.id}>
                    {type.name}
                  </option>
                );
              })}
            </select>
          </div>
          
          <div>
            <label className="label">Date Range</label>
            <select
              value={dateRange}
              onChange={(e) => setDateRange(e.target.value)}
              className="input"
            >
              <option value="7">Last 7 days</option>
              <option value="30">Last 30 days</option>
              <option value="90">Last 90 days</option>
              <option value="365">Last year</option>
            </select>
          </div>
          
          {reportType === 'cattle' && (
            <div>
              <label className="label">Select Cattle</label>
              <select
                value={cattleFilter}
                onChange={(e) => setCattleFilter(e.target.value)}
                className="input"
              >
                <option value="all">All Cattle</option>
                {cattleList.map(cattle => (
                  <option key={cattle.id} value={cattle.id}>
                    {cattle.tag_id}
                  </option>
                ))}
              </select>
            </div>
          )}
          
          <div className="flex items-end">
            <button
              onClick={generateReport}
              disabled={generating}
              className="btn-primary w-full flex items-center justify-center"
            >
              <RefreshCw className={`h-4 w-4 mr-2 ${generating ? 'animate-spin' : ''}`} />
              {generating ? 'Generating...' : 'Generate Report'}
            </button>
          </div>
        </div>
      </div>

      {/* Report Content */}
      {reportData && (
        <div className="space-y-6">
          {/* Report Header */}
          <div className="flex justify-between items-center">
            <div>
              <h2 className="text-xl font-bold text-gray-900">
                {reportTypes.find(t => t.id === reportData.type)?.name} Report
              </h2>
              <p className="text-sm text-gray-500">
                Generated on {new Date().toLocaleDateString()} for {reportData.period}
              </p>
            </div>
            <button
              onClick={downloadReport}
              className="btn-success flex items-center"
            >
              <Download className="h-4 w-4 mr-2" />
              Download CSV
            </button>
          </div>

          {/* Report Content */}
          {renderReportContent()}
        </div>
      )}

      {/* Report Types Info */}
      <div className="card p-6 bg-gray-50">
        <h3 className="text-lg font-medium text-gray-900 mb-4">Available Report Types</h3>
        <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
          {reportTypes.map(type => {
            const Icon = type.icon;
            return (
              <div key={type.id} className="flex items-start space-x-3">
                <Icon className="h-5 w-5 text-primary-600 mt-1" />
                <div>
                  <h4 className="font-medium text-gray-900">{type.name}</h4>
                  <p className="text-sm text-gray-600">
                    {type.id === 'summary' && 'Overview of farm performance and key metrics'}
                    {type.id === 'milk' && 'Detailed milk production analysis and trends'}
                    {type.id === 'health' && 'Health status and disease monitoring summary'}
                    {type.id === 'predictions' && 'AI prediction accuracy and performance metrics'}
                    {type.id === 'cattle' && 'Individual cattle performance and health records'}
                  </p>
                </div>
              </div>
            );
          })}
        </div>
      </div>
    </div>
  );
};

export default Reports;
