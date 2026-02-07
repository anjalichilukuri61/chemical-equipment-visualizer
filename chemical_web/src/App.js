import React, { useState, useEffect } from 'react';
import Login from './components/Login';
import Dashboard from './components/Dashboard';
import './App.css';

function App() {
  const [credentials, setCredentials] = useState(null);

  useEffect(() => {
    const savedCredentials = localStorage.getItem('credentials');
    if (savedCredentials) {
      setCredentials(JSON.parse(savedCredentials));
    }
  }, []);

  const handleLogin = (creds) => {
    setCredentials(creds);
  };

  const handleLogout = () => {
    setCredentials(null);
    localStorage.removeItem('credentials');
  };

  return (
    <div className="App">
      {credentials ? (
        <Dashboard credentials={credentials} onLogout={handleLogout} />
      ) : (
        <Login onLogin={handleLogin} />
      )}
    </div>
  );
}

export default App;
