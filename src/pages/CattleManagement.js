import React, { useState, useEffect } from 'react';
import { 
  Search, 
  Filter, 
  Eye, 
  TrendingUp, 
  Heart,
  Calendar,
  Scale,
  Tag
} from 'lucide-react';
import { Line } from 'react-chartjs-2';
import {
  Chart as ChartJS,
  CategoryScale,
  LinearScale,
  PointElement,
  LineElement,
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
  Title,
  Tooltip,
  Legend
);

const CattleManagement = () => {
  const [cattleList, setCattleList] = useState([]);
  const [selectedCattle, setSelectedCattle] = useState(null);
  const [loading, setLoading] = useState(true);
  const [searchTerm, setSearchTerm] = useState('');
  const [filterBreed, setFilterBreed] = useState('');
  const [showDetails, setShowDetails] = useState(false);

  useEffect(() => {
    fetchCattleList();
  }, []);

  const fetchCattleList = async () => {
    try {
      const data = await apiService.getCattleList();
      setCattleList(data.cattle || []);
    } catch (error) {
      toast.error('Failed to fetch cattle list');
      console.error('Cattle list error:', error);
    } finally {
      setLoading(false);
    }
  };

  const fetchCattleDetails = async (cattleId) => {
    try {
      const data = await apiService.getCattleDetails(cattleId);
      setSelectedCattle(data);
      setShowDetails(true);
    } catch (error) {
      toast.error('Failed to fetch cattle details');
      console.error('Cattle details error:', error);
    }
  };

  const filteredCattle = cattleList.filter(cattle => {
    const matchesSearch = cattle.tag_id.toLowerCase().includes(searchTerm.toLowerCase()) ||
                         cattle.breed.toLowerCase().includes(searchTerm.toLowerCase());
    const matchesBreed = !filterBreed || cattle.breed === filterBreed;
    return matchesSearch && matchesBreed;
  });

  const uniqueBreeds = [...new Set(cattleList.map(cattle => cattle.breed))];

  const getHealthStatusColor = (status) => {
    if (status === 'Healthy') return 'text-success-600 bg-success-50';
    return 'text-danger-600 bg-danger-50';
  };

  const formatDate = (dateString) => {
    return new Date(dateString).toLocaleDateString();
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
      <div className="flex justify-between items-center">
        <div>
          <h1 className="text-2xl font-bold text-gray-900">Cattle Management</h1>
          <p className="mt-1 text-sm text-gray-500">
            Manage and monitor your cattle inventory
          </p>
        </div>
        <button
          onClick={() => window.location.href = '/upload'}
          className="btn-primary"
        >
          Add New Cattle
        </button>
      </div>

      {/* Filters */}
      <div className="card p-4">
        <div className="grid grid-cols-1 gap-4 sm:grid-cols-3">
          <div>
            <label className="label">Search</label>
            <div className="relative">
              <Search className="absolute left-3 top-1/2 transform -translate-y-1/2 h-4 w-4 text-gray-400" />
              <input
                type="text"
                placeholder="Search by tag ID or breed..."
                value={searchTerm}
                onChange={(e) => setSearchTerm(e.target.value)}
                className="input pl-10"
              />
            </div>
          </div>
          <div>
            <label className="label">Filter by Breed</label>
            <select
              value={filterBreed}
              onChange={(e) => setFilterBreed(e.target.value)}
              className="input"
            >
              <option value="">All Breeds</option>
              {uniqueBreeds.map(breed => (
                <option key={breed} value={breed}>{breed}</option>
              ))}
            </select>
          </div>
          <div className="flex items-end">
            <button
              onClick={() => {
                setSearchTerm('');
                setFilterBreed('');
              }}
              className="btn-outline w-full"
            >
              Clear Filters
            </button>
          </div>
        </div>
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
        {/* Cattle List */}
        <div className="lg:col-span-2">
          <div className="card">
            <div className="px-6 py-4 border-b border-gray-200">
              <h3 className="text-lg font-medium text-gray-900">
                Cattle List ({filteredCattle.length})
              </h3>
            </div>
            <div className="divide-y divide-gray-200">
              {filteredCattle.map((cattle) => (
                <div key={cattle.id} className="p-6 hover:bg-gray-50">
                  <div className="flex items-center justify-between">
                    <div className="flex items-center space-x-4">
                      <div className="flex-shrink-0">
                        <div className="h-12 w-12 rounded-full bg-primary-100 flex items-center justify-center">
                          <Tag className="h-6 w-6 text-primary-600" />
                        </div>
                      </div>
                      <div>
                        <h4 className="text-lg font-medium text-gray-900">
                          {cattle.tag_id}
                        </h4>
                        <div className="flex items-center space-x-4 text-sm text-gray-500">
                          <span className="flex items-center">
                            <Scale className="h-4 w-4 mr-1" />
                            {cattle.weight} kg
                          </span>
                          <span>{cattle.breed}</span>
                          <span className="flex items-center">
                            <Calendar className="h-4 w-4 mr-1" />
                            {Math.floor((new Date() - new Date(cattle.birth_date)) / (365.25 * 24 * 60 * 60 * 1000))} years
                          </span>
                        </div>
                      </div>
                    </div>
                    <div className="flex items-center space-x-2">
                      <div className={`px-3 py-1 rounded-full text-sm font-medium ${getHealthStatusColor(cattle.latest_health_status)}`}>
                        {cattle.latest_health_status}
                      </div>
                      <div className="flex space-x-2">
                        <button
                          onClick={() => fetchCattleDetails(cattle.id)}
                          className="p-2 text-gray-400 hover:text-primary-600"
                          title="View Details"
                        >
                          <Eye className="h-5 w-5" />
                        </button>
                        <button
                          onClick={() => window.location.href = `/predictions?cattle=${cattle.id}`}
                          className="p-2 text-gray-400 hover:text-primary-600"
                          title="View Predictions"
                        >
                          <TrendingUp className="h-5 w-5" />
                        </button>
                      </div>
                    </div>
                  </div>
                  {cattle.latest_milk_yield && (
                    <div className="mt-3 flex items-center text-sm text-gray-600">
                      <span className="mr-4">Latest Yield: <strong>{cattle.latest_milk_yield.toFixed(1)}L</strong></span>
                      <span className="flex items-center">
                        <Heart className="h-4 w-4 mr-1" />
                        Health: {cattle.latest_health_status}
                      </span>
                    </div>
                  )}
                </div>
              ))}
            </div>
          </div>
        </div>

        {/* Cattle Details Sidebar */}
        {showDetails && selectedCattle && (
          <div className="lg:col-span-1">
            <div className="card">
              <div className="px-6 py-4 border-b border-gray-200 flex justify-between items-center">
                <h3 className="text-lg font-medium text-gray-900">
                  {selectedCattle.cattle.tag_id}
                </h3>
                <button
                  onClick={() => setShowDetails(false)}
                  className="text-gray-400 hover:text-gray-600"
                >
                  ×
                </button>
              </div>
              <div className="p-6 space-y-6">
                {/* Basic Info */}
                <div>
                  <h4 className="text-sm font-medium text-gray-900 mb-3">Basic Information</h4>
                  <div className="space-y-2 text-sm">
                    <div className="flex justify-between">
                      <span className="text-gray-500">Breed:</span>
                      <span className="font-medium">{selectedCattle.cattle.breed}</span>
                    </div>
                    <div className="flex justify-between">
                      <span className="text-gray-500">Age:</span>
                      <span className="font-medium">{selectedCattle.cattle.age_years} years</span>
                    </div>
                    <div className="flex justify-between">
                      <span className="text-gray-500">Weight:</span>
                      <span className="font-medium">{selectedCattle.cattle.weight} kg</span>
                    </div>
                    <div className="flex justify-between">
                      <span className="text-gray-500">Gender:</span>
                      <span className="font-medium">{selectedCattle.cattle.gender}</span>
                    </div>
                  </div>
                </div>

                {/* Statistics */}
                <div>
                  <h4 className="text-sm font-medium text-gray-900 mb-3">Statistics (30 days)</h4>
                  <div className="space-y-2 text-sm">
                    <div className="flex justify-between">
                      <span className="text-gray-500">Total Milk:</span>
                      <span className="font-medium">{selectedCattle.statistics.total_milk_yield_30_days.toFixed(1)}L</span>
                    </div>
                    <div className="flex justify-between">
                      <span className="text-gray-500">Avg Daily:</span>
                      <span className="font-medium">{selectedCattle.statistics.average_daily_yield.toFixed(1)}L</span>
                    </div>
                    <div className="flex justify-between">
                      <span className="text-gray-500">Records:</span>
                      <span className="font-medium">{selectedCattle.statistics.records_count.milk}</span>
                    </div>
                  </div>
                </div>

                {/* Recent Milk Production Chart */}
                {selectedCattle.recent_records.milk.length > 0 && (
                  <div>
                    <h4 className="text-sm font-medium text-gray-900 mb-3">Recent Milk Production</h4>
                    <div className="h-32">
                      <Line
                        data={{
                          labels: selectedCattle.recent_records.milk.slice(0, 7).map(record => 
                            new Date(record.date).toLocaleDateString()
                          ).reverse(),
                          datasets: [{
                            label: 'Daily Yield (L)',
                            data: selectedCattle.recent_records.milk.slice(0, 7).map(record => 
                              record.total_yield
                            ).reverse(),
                            borderColor: 'rgb(14, 165, 233)',
                            backgroundColor: 'rgba(14, 165, 233, 0.1)',
                            tension: 0.1,
                          }],
                        }}
                        options={{
                          responsive: true,
                          maintainAspectRatio: false,
                          plugins: {
                            legend: {
                              display: false,
                            },
                          },
                          scales: {
                            y: {
                              beginAtZero: true,
                              ticks: {
                                stepSize: 5,
                              },
                            },
                          },
                        }}
                      />
                    </div>
                  </div>
                )}

                {/* Recent Health Records */}
                {selectedCattle.recent_records.health.length > 0 && (
                  <div>
                    <h4 className="text-sm font-medium text-gray-900 mb-3">Recent Health</h4>
                    <div className="space-y-2">
                      {selectedCattle.recent_records.health.slice(0, 3).map((record, index) => (
                        <div key={index} className="text-sm p-2 bg-gray-50 rounded">
                          <div className="flex justify-between">
                            <span>{new Date(record.date).toLocaleDateString()}</span>
                            <span className="font-medium">
                              {record.body_temperature}°C
                            </span>
                          </div>
                          {record.disease_diagnosed && (
                            <div className="text-danger-600 text-xs mt-1">
                              {record.disease_diagnosed}
                            </div>
                          )}
                        </div>
                      ))}
                    </div>
                  </div>
                )}

                {/* Actions */}
                <div className="space-y-2">
                  <button
                    onClick={() => window.location.href = `/predictions?cattle=${selectedCattle.cattle.id}`}
                    className="btn-primary w-full"
                  >
                    View Predictions
                  </button>
                  <button
                    onClick={() => window.location.href = `/reports?cattle=${selectedCattle.cattle.id}`}
                    className="btn-outline w-full"
                  >
                    Generate Report
                  </button>
                </div>
              </div>
            </div>
          </div>
        )}
      </div>
    </div>
  );
};

export default CattleManagement;
