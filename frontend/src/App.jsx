import React, { useState, useEffect } from 'react';
import { MapContainer, TileLayer, Marker, Popup, useMap, ZoomControl } from 'react-leaflet';
import L from 'leaflet';
import 'leaflet/dist/leaflet.css';
import { UploadCloud, CheckCircle, AlertTriangle, AlertOctagon, MapPin, Activity, X, BarChart2, Map as MapIcon, ShieldAlert, Menu } from 'lucide-react';
import axios from 'axios';
import { PieChart, Pie, Cell, Tooltip, ResponsiveContainer, BarChart, Bar, XAxis, YAxis } from 'recharts';

delete L.Icon.Default.prototype._getIconUrl;
L.Icon.Default.mergeOptions({
  iconRetinaUrl: 'https://unpkg.com/leaflet@1.9.4/dist/images/marker-icon-2x.png',
  iconUrl: 'https://unpkg.com/leaflet@1.9.4/dist/images/marker-icon.png',
  shadowUrl: 'https://unpkg.com/leaflet@1.9.4/dist/images/marker-shadow.png',
});

const createMarkerIcon = (color) => {
  return new L.DivIcon({
    className: 'custom-div-icon',
    html: `<div style="background-color: ${color};" class="marker-pin"></div><div class="marker-pulse" style="background-color: ${color};"></div>`,
    iconSize: [30, 42],
    iconAnchor: [15, 42]
  });
};

const iconGood = createMarkerIcon('#10b981');
const iconMod = createMarkerIcon('#eab308');
const iconPoor = createMarkerIcon('#ef4444');

// Dynamically use the production backend URL if deployed, otherwise fallback to local 8000
const BASE_API_URL = import.meta.env.VITE_API_URL || "http://localhost:8000";

function App() {
  const [data, setData] = useState([]);
  const [isUploading, setIsUploading] = useState(false);
  const [showUploadModal, setShowUploadModal] = useState(false);
  const [selectedFile, setSelectedFile] = useState(null);
  const [activeTab, setActiveTab] = useState('MAP'); // MAP or ANALYTICS
  const [isSidebarOpen, setIsSidebarOpen] = useState(true);
  
  const mapCenter = [20.5937, 78.9629]; 
  const defaultZoom = 5;

  const [latInput, setLatInput] = useState(mapCenter[0]);
  const [lngInput, setLngInput] = useState(mapCenter[1]);

  useEffect(() => {
    fetchData();
  }, []);

  const fetchData = async () => {
    try {
      const response = await axios.get(`${BASE_API_URL}/results`);
      setData(response.data);
    } catch (error) {
      console.error("Error fetching map data", error);
    }
  };

  const handleFileChange = (e) => {
    if (e.target.files && e.target.files[0]) {
      setSelectedFile(e.target.files[0]);
    }
  };

  const handleUpload = async () => {
    if (!selectedFile) return;
    setIsUploading(true);

    const formData = new FormData();
    formData.append('file', selectedFile);
    formData.append('lat', parseFloat(latInput));
    formData.append('lng', parseFloat(lngInput));

    try {
      await axios.post(`${BASE_API_URL}/upload`, formData, {
        headers: { 'Content-Type': 'multipart/form-data' }
      });
      await fetchData();
      setShowUploadModal(false);
      setSelectedFile(null);
    } catch (err) {
      console.error('Upload failed', err);
      alert("Upload failed. Ensure backend is running.");
    } finally {
      setIsUploading(false);
    }
  };

  const renderAnalytics = () => {
    const total = data.length;
    const good = data.filter(d => d.classification === 'Good').length;
    const mod = data.filter(d => d.classification === 'Moderate').length;
    const poor = data.filter(d => d.classification === 'Poor').length;
    
    // Financial Cost Assuming $150 per sign replacement and $50 for repair
    const replacementCost = (poor * 150) + (mod * 50); 
    
    const pieData = [
       { name: 'Optimal', value: good },
       { name: 'Degraded', value: mod },
       { name: 'Critical', value: poor }
    ];
    const COLORS = ['#10b981', '#eab308', '#ef4444'];

    return (
      <div className="analytics-view">
        <h2 style={{marginBottom: '20px'}}>Executive Safety & Financial Dashboard</h2>
        
        <div className="stats-grid" style={{gridTemplateColumns: '1fr 1fr 1fr 1fr', marginBottom: '30px'}}>
           <div className="stat-card" style={{flexDirection: 'column', alignItems: 'flex-start'}}>
                <span className="stat-label">Total Analyzed</span>
                <span className="stat-value">{total} Signs</span>
           </div>
           <div className="stat-card" style={{flexDirection: 'column', alignItems: 'flex-start'}}>
                <span className="stat-label">Critical Priority</span>
                <span className="stat-value" style={{color: '#ef4444'}}>{poor} Issues</span>
           </div>
           <div className="stat-card" style={{flexDirection: 'column', alignItems: 'flex-start'}}>
                <span className="stat-label">Est. Action Cost</span>
                <span className="stat-value" style={{color: '#eab308'}}>${replacementCost}</span>
           </div>
           <div className="stat-card" style={{flexDirection: 'column', alignItems: 'flex-start'}}>
                <span className="stat-label">Infrastructure Health</span>
                <span className="stat-value">{(total > 0 ? (good/total)*100 : 0).toFixed(1)}%</span>
           </div>
        </div>

        <div style={{display: 'flex', gap: '20px', height: '400px'}}>
          <div className="glass-panel" style={{flex: 1, padding: '20px', borderRadius: '16px'}}>
            <h3>Health Distribution</h3>
            <ResponsiveContainer width="100%" height="90%">
              <PieChart>
                <Pie data={pieData} innerRadius={80} outerRadius={120} paddingAngle={5} dataKey="value">
                  {pieData.map((entry, index) => (
                    <Cell key={`cell-${index}`} fill={COLORS[index % COLORS.length]} />
                  ))}
                </Pie>
                <Tooltip contentStyle={{background: 'rgba(15,23,42,0.9)', border: 'none', borderRadius: '8px'}}/>
              </PieChart>
            </ResponsiveContainer>
          </div>

          <div className="glass-panel" style={{flex: 1, padding: '20px', borderRadius: '16px'}}>
            <h3>Top Priority Work Orders</h3>
            <div style={{marginTop: '20px', display: 'flex', flexDirection: 'column', gap: '10px', overflowY: 'auto', maxHeight: '300px'}}>
               {data.filter(d => d.priority_score > 50).sort((a,b) => b.priority_score - a.priority_score).map((item, i) => (
                  <div key={i} style={{background: 'rgba(0,0,0,0.3)', padding: '15px', borderRadius: '8px', borderLeft: `4px solid ${item.priority_score > 75 ? '#ef4444' : '#eab308'}`}}>
                     <div style={{display: 'flex', justifyContent: 'space-between'}}>
                        <strong>Priority {item.priority_score}</strong>
                        <span style={{fontSize: '0.8rem', color: '#94a3b8'}}>[{item.latitude.toFixed(2)}, {item.longitude.toFixed(2)}]</span>
                     </div>
                     <p style={{fontSize: '0.9rem', marginTop: '5px'}}>{item.recommendation}</p>
                  </div>
               ))}
               {data.filter(d => d.priority_score > 50).length === 0 && <p style={{color: '#94a3b8'}}>No urgent work orders necessary.</p>}
            </div>
          </div>
        </div>
      </div>
    );
  };

  return (
    <div className="dashboard-container">
      {isSidebarOpen && (
        <aside className="glass-panel sidebar">
          <div className="sidebar-header">
            <div className="logo-container">
              <Activity className="icon-pulse" size={32} color="#3b82f6" />
              <h1>LuminaDetect</h1>
            </div>
            <p className="subtitle">AI Retroreflectivity Platform</p>
          </div>

          {/* Tab Navigation */}
          <div className="tab-nav" style={{display: 'flex', gap: '10px', marginTop: '20px', marginBottom: '10px'}}>
             <button onClick={() => setActiveTab('MAP')} className={`tab-btn ${activeTab === 'MAP' ? 'active' : ''}`}><MapIcon size={18}/> Digital Twin</button>
             <button onClick={() => setActiveTab('ANALYTICS')} className={`tab-btn ${activeTab === 'ANALYTICS' ? 'active' : ''}`}><BarChart2 size={18}/> Analytics</button>
          </div>

          <button className="primary-btn pulse-glow" onClick={() => setShowUploadModal(true)} style={{marginTop: '20px'}}>
            <UploadCloud size={20} /> Process New Frame
          </button>

          <div className="recent-activity" style={{marginTop: '20px', overflowY: 'auto', flex: 1}}>
            <h3>Recent Uploads</h3>
            <ul className="activity-list">
              {data.slice().reverse().slice(0, 8).map((item, i) => (
                <li key={i} className="activity-item">
                  <ShieldAlert size={16} color={
                      item.classification === 'Good' ? '#10b981' : 
                      item.classification === 'Moderate' ? '#eab308' : '#ef4444'
                  } />
                  <div className="act-details">
                    <span className="act-coord">Pri: {item.priority_score || 0} | [{item.latitude.toFixed(2)}, {item.longitude.toFixed(2)}]</span>
                    <span className="act-score">Score: {item.score}%</span>
                  </div>
                </li>
              ))}
            </ul>
          </div>
        </aside>
      )}

      <main className="main-content">
        {!isSidebarOpen && (
           <button className="hamburger-btn" onClick={() => setIsSidebarOpen(true)}>
              <Menu size={24} />
           </button>
        )}
        {isSidebarOpen && (
           <button className="hamburger-btn" onClick={() => setIsSidebarOpen(false)} style={{left: '360px', borderRadius: '50%', padding: '8px', zIndex: 1001}}>
              <X size={20} />
           </button>
        )}
        
        {activeTab === 'MAP' ? (
          <div className="map-view">
            <MapContainer center={mapCenter} zoom={defaultZoom} zoomControl={false} style={{ height: '100%', width: '100%' }}>
              <TileLayer
                url="https://{s}.basemaps.cartocdn.com/dark_all/{z}/{x}/{y}{r}.png"
                attribution='&copy; <a href="https://carto.com/attributions">CARTO</a>'
              />
              <ZoomControl position="bottomright" />
              
              {data.map((item, index) => {
                 const icon = item.classification === 'Good' ? iconGood : 
                              item.classification === 'Moderate' ? iconMod : iconPoor;
                 const imageUrl = item.annotated_image_path ? `${BASE_API_URL}/${item.annotated_image_path.replace(/\\/g, '/')}` : null;
                 
                 return (
                  <Marker key={index} position={[item.latitude, item.longitude]} icon={icon}>
                    <Popup className="glass-popup" minWidth={300}>
                      <div className="popup-content">
                        {imageUrl && (
                          <div style={{width: '100%', height: '150px', backgroundImage: `url(${imageUrl})`, backgroundSize: 'cover', backgroundPosition: 'center', borderRadius: '8px', marginBottom: '10px'}}></div>
                        )}
                        <div style={{display: 'flex', justifyContent: 'space-between', alignItems: 'center'}}>
                            <span className="badge" style={{
                              backgroundColor: item.classification === 'Good' ? 'rgba(16, 185, 129, 0.2)' : 
                                              item.classification === 'Moderate' ? 'rgba(234, 179, 8, 0.2)' : 'rgba(239, 68, 68, 0.2)',
                              color: item.classification === 'Good' ? '#10b981' : 
                                     item.classification === 'Moderate' ? '#eab308' : '#ef4444'
                            }}>
                              {item.classification}
                            </span>
                            <span style={{fontSize: '0.8rem', color: '#94a3b8'}}>Tested {new Date(item.timestamp).toLocaleDateString()}</span>
                        </div>
                        
                        <h4 style={{marginTop: '10px'}}>Score: {item.score}% | Priority: <span style={{color: item.priority_score > 75 ? '#ef4444' : '#eab308'}}>{item.priority_score || 'N/A'}</span></h4>
                        <p style={{color: '#60a5fa', fontWeight: 'bold', margin: '5px 0'}}>{item.recommendation}</p>
                        
                        <div className="weather-sims" style={{marginTop: '10px', background: 'rgba(0,0,0,0.3)', padding: '10px', borderRadius: '8px'}}>
                           <strong style={{fontSize: '0.8rem', color: '#cbd5e1'}}>AI Stress Tests</strong>
                           <div style={{display: 'flex', justifyContent: 'space-between', fontSize: '0.8rem', marginTop: '5px'}}>
                              <span>🌫️ Fog: {(item.sim_fog_score || 0).toFixed(1)}%</span>
                              <span>🌧️ Rain: {(item.sim_rain_score || 0).toFixed(1)}%</span>
                              <span>🌙 Night: {(item.sim_night_score || 0).toFixed(1)}%</span>
                           </div>
                        </div>
                      </div>
                    </Popup>
                  </Marker>
                 )
              })}
            </MapContainer>
          </div>
        ) : (
           <div className="analytics-container" style={{padding: '40px', overflowY: 'auto', height: '100%'}}>
              {renderAnalytics()}
           </div>
        )}
      </main>

      {/* Upload Modal */}
      {showUploadModal && (
        <div className="modal-overlay">
          <div className="glass-modal">
            <button className="close-btn" onClick={() => setShowUploadModal(false)}>
              <X size={24} />
            </button>
            <h2>Process New Frame</h2>
            <p>Upload a camera capture for immediate AI Evaluation & Stress Testing.</p>
            
            <div className="file-drop-zone">
              <input type="file" onChange={handleFileChange} accept="image/*" id="file-upload" />
              <label htmlFor="file-upload">
                <UploadCloud size={48} color="#60a5fa" />
                <span>{selectedFile ? selectedFile.name : "Click or drag to upload image"}</span>
              </label>
            </div>

            <div className="coordinate-inputs" style={{ display: 'flex', gap: '10px', marginTop: '10px' }}>
              <div style={{ flex: 1 }}>
                <label style={{ fontSize: '0.8rem', color: '#94a3b8' }}>Latitude</label>
                <input 
                  type="number" step="0.0001" value={latInput} onChange={(e) => setLatInput(e.target.value)}
                  style={{ width: '100%', padding: '10px', background: 'rgba(255,255,255,0.1)', border: '1px solid rgba(255,255,255,0.2)', color: 'white', borderRadius: '8px' }}
                />
              </div>
              <div style={{ flex: 1 }}>
                <label style={{ fontSize: '0.8rem', color: '#94a3b8' }}>Longitude</label>
                <input 
                  type="number" step="0.0001" value={lngInput} onChange={(e) => setLngInput(e.target.value)}
                  style={{ width: '100%', padding: '10px', background: 'rgba(255,255,255,0.1)', border: '1px solid rgba(255,255,255,0.2)', color: 'white', borderRadius: '8px' }}
                />
              </div>
            </div>

            <button className={`primary-btn ${isUploading ? 'loading' : ''}`} onClick={handleUpload} disabled={isUploading || !selectedFile}>
              {isUploading ? 'Evaluating Priority & Simulations...' : 'Run Full Analysis'}
            </button>
          </div>
        </div>
      )}
    </div>
  );
}

export default App;
