import React, { useState, useEffect } from 'react';
import axios from 'axios';
import EquipmentChart from './EquipmentChart';
import './Dashboard.css';

const Dashboard = ({ credentials, onLogout }) => {
  const [summary, setSummary] = useState(null);
  const [history, setHistory] = useState([]);
  const [selectedFile, setSelectedFile] = useState(null);
  const [uploading, setUploading] = useState(false);
  const [message, setMessage] = useState('');
  const [messageType, setMessageType] = useState('success');

  useEffect(() => {
    fetchSummary();
    fetchHistory();
  }, []);

  const fetchSummary = async () => {
    try {
      const response = await axios.get('http://localhost:8000/api/summary/', {
        auth: credentials
      });
      setSummary(response.data);
    } catch (error) {
      if (error.response && error.response.status !== 404) {
        showMessage('Error fetching summary data', 'error');
      }
    }
  };

  const fetchHistory = async () => {
    try {
      const response = await axios.get('http://localhost:8000/api/history/', {
        auth: credentials
      });
      setHistory(response.data);
    } catch (error) {
      console.error('Error fetching history:', error);
    }
  };

  const showMessage = (msg, type = 'success') => {
    setMessage(msg);
    setMessageType(type);
    setTimeout(() => setMessage(''), 5000);
  };

  const handleFileSelect = (e) => {
    const file = e.target.files[0];
    if (file) {
      if (!file.name.endsWith('.csv')) {
        showMessage('Please select a CSV file', 'error');
        return;
      }
      setSelectedFile(file);
      setMessage('');
    }
  };

  const handleUpload = async () => {
    if (!selectedFile) {
      showMessage('Please select a file first', 'error');
      return;
    }

    setUploading(true);
    setMessage('');

    const formData = new FormData();
    formData.append('file', selectedFile);

    try {
      const response = await axios.post('http://localhost:8000/api/upload/', formData, {
        auth: credentials,
        headers: {
          'Content-Type': 'multipart/form-data'
        }
      });
      
      if (response.data.error) {
        showMessage(response.data.error, 'error');
      } else {
        setSummary(response.data);
        showMessage('File uploaded successfully!', 'success');
        setSelectedFile(null);
        fetchHistory();
        // Reset file input
        document.getElementById('csvFileInput').value = '';
      }
    } catch (error) {
      const errorMsg = error.response?.data?.error || 'Error uploading file';
      showMessage(errorMsg, 'error');
    } finally {
      setUploading(false);
    }
  };

  const downloadReport = async (id) => {
    try {
      const response = await axios.get(`http://localhost:8000/api/report/${id}/`, {
        auth: credentials,
        responseType: 'blob'
      });
      
      const url = window.URL.createObjectURL(new Blob([response.data]));
      const link = document.createElement('a');
      link.href = url;
      link.setAttribute('download', `equipment_report_${id}.pdf`);
      document.body.appendChild(link);
      link.click();
      link.remove();
      showMessage('Report downloaded successfully!', 'success');
    } catch (error) {
      showMessage('Error downloading report', 'error');
    }
  };

  return (
    <div className="dashboard">
      <header className="dashboard-header">
        <h1>Chemical Equipment Dashboard</h1>
        <button onClick={onLogout} className="logout-btn">Logout</button>
      </header>

      <div className="upload-section">
        <h2>📁 CSV Upload</h2>
        <div className="upload-controls">
          <input 
            type="file" 
            accept=".csv" 
            onChange={handleFileSelect}
            id="csvFileInput"
          />
          <button 
            onClick={handleUpload} 
            disabled={uploading || !selectedFile}
            className={uploading ? 'loading' : ''}
          >
            {uploading ? (
              <>
                <span className="loading"></span> Uploading...
              </>
            ) : (
              '📤 Upload'
            )}
          </button>
        </div>
        {message && (
          <div className={`message ${messageType}`}>
            {message}
          </div>
        )}
      </div>

      {summary && (
        <div className="summary-section">
          <h2>📊 Summary Statistics</h2>
          <div className="stats-grid">
            <div className="stat-card">
              <h3>🏭 Total Equipment</h3>
              <p>{summary.total_equipment_count}</p>
            </div>
            <div className="stat-card">
              <h3>💧 Average Flowrate</h3>
              <p>{summary.average_flowrate}</p>
            </div>
            <div className="stat-card">
              <h3>🔧 Average Pressure</h3>
              <p>{summary.average_pressure}</p>
            </div>
            <div className="stat-card">
              <h3>🌡️ Average Temperature</h3>
              <p>{summary.average_temperature}</p>
            </div>
          </div>
        </div>
      )}

      {summary && (
        <div className="chart-section">
          <h2>📈 Equipment Type Distribution</h2>
          <EquipmentChart data={summary.equipment_type_distribution} />
        </div>
      )}

      <div className="history-section">
        <h2>📋 Upload History</h2>
        {history.length > 0 ? (
          <table className="history-table">
            <thead>
              <tr>
                <th>Filename</th>
                <th>Upload Time</th>
                <th>Total Count</th>
                <th>Actions</th>
              </tr>
            </thead>
            <tbody>
              {history.map((item) => (
                <tr key={item.id}>
                  <td>{item.filename}</td>
                  <td>{new Date(item.upload_time).toLocaleString()}</td>
                  <td>{item.total_count}</td>
                  <td>
                    <button onClick={() => downloadReport(item.id)}>
                      📄 Download Report
                    </button>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        ) : (
          <p style={{ textAlign: 'center', color: '#6c757d', fontStyle: 'italic' }}>
            No upload history available
          </p>
        )}
      </div>
    </div>
  );
};

export default Dashboard;
