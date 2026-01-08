import React, { useState, useEffect } from 'react';
import axios from 'axios';

interface FileInfo {
  name: string;
  size: number;
  formatted_size: string;
}

interface FileListProps {
  refreshTrigger: number;
}

interface SnowflakeFilesResponse {
  files: FileInfo[];
  status: string;
}

interface GCSFilesResponse {
  files: FileInfo[];
  status: string;
}

const FileList: React.FC<FileListProps> = ({ refreshTrigger }) => {
  const [snowflakeFiles, setSnowflakeFiles] = useState<FileInfo[]>([]);
  const [gcsFiles, setGcsFiles] = useState<FileInfo[]>([]);
  const [loading, setLoading] = useState(false);
  const [syncLoading, setSyncLoading] = useState(false);
  const [error, setError] = useState<string>('');
  const [activeTab, setActiveTab] = useState<'snowflake' | 'gcs'>('snowflake');

  const fetchFiles = async () => {
    setLoading(true);
    setError('');
    
    try {
      const [snowflakeResponse, gcsResponse] = await Promise.all([
        axios.get<SnowflakeFilesResponse>('http://localhost:8000/api/snowflake-files'),
        axios.get<GCSFilesResponse>('http://localhost:8000/api/gcs-files')
      ]);
      setSnowflakeFiles(snowflakeResponse.data.files || []);
      setGcsFiles(gcsResponse.data.files || []);
    } catch (error: any) {
      console.error('Error fetching files:', error);
      setError('Failed to load files: ' + (error.response?.data?.error || 'Unknown error'));
    } finally {
      setLoading(false);
    }
  };

  const handleSyncAll = async () => {
    setSyncLoading(true);
    try {
      await axios.post('http://localhost:8000/api/sync-all-files');
      alert('Sync initiated! Check AI Assistant for progress.');
      fetchFiles(); // Refresh both lists
    } catch (error: any) {
      console.error('Error syncing files:', error);
      alert('Failed to sync files. Please try again.');
    } finally {
      setSyncLoading(false);
    }
  };

  useEffect(() => {
    fetchFiles();
  }, [refreshTrigger]);

  const handleTransferFile = async (filename: string) => {
    // This could trigger a direct transfer or send a message to the chat
    const message = `Please transfer ${filename} from Snowflake to Google Cloud Storage`;
    
    try {
      await axios.post('http://localhost:8000/api/chat', {
        message,
        session_id: Math.random().toString(36).substring(7)
      });
      
      // Could show a success message or redirect to chat
      alert(`Transfer request sent for ${filename}. Check the AI Assistant tab for progress.`);
    } catch (error) {
      console.error('Error initiating transfer:', error);
      alert('Failed to initiate transfer. Please try using the AI Assistant directly.');
    }
  };

  return (
    <div className="p-6">
      <div className="max-w-4xl mx-auto">
        <div className="flex items-center justify-between mb-6">
          <div>
            <h2 className="text-2xl font-bold text-gray-900 mb-2">File Management</h2>
            <p className="text-gray-600">
              View and manage files in Snowflake and Google Cloud Storage
            </p>
          </div>
          <div className="flex space-x-2">
            <button
              onClick={handleSyncAll}
              disabled={syncLoading}
              className="px-4 py-2 bg-green-500 text-white rounded-lg hover:bg-green-600 disabled:opacity-50 transition-colors"
            >
              {syncLoading ? (
                <div className="flex items-center space-x-2">
                  <div className="animate-spin w-4 h-4 border-2 border-white border-t-transparent rounded-full"></div>
                  <span>Syncing...</span>
                </div>
              ) : (
                'Sync All to GCS'
              )}
            </button>
            <button
              onClick={fetchFiles}
              disabled={loading}
              className="px-4 py-2 bg-blue-500 text-white rounded-lg hover:bg-blue-600 disabled:opacity-50 transition-colors"
            >
              {loading ? (
                <div className="flex items-center space-x-2">
                  <div className="animate-spin w-4 h-4 border-2 border-white border-t-transparent rounded-full"></div>
                  <span>Loading...</span>
                </div>
              ) : (
                'Refresh'
              )}
            </button>
          </div>
        </div>

        {/* Tab Navigation */}
        <div className="mb-6">
          <div className="border-b border-gray-200">
            <nav className="-mb-px flex space-x-8">
              <button
                onClick={() => setActiveTab('snowflake')}
                className={`py-2 px-1 border-b-2 font-medium text-sm ${
                  activeTab === 'snowflake'
                    ? 'border-blue-500 text-blue-600'
                    : 'border-transparent text-gray-500 hover:text-gray-700 hover:border-gray-300'
                }`}
              >
                ❄️ Snowflake Files ({snowflakeFiles.length})
              </button>
              <button
                onClick={() => setActiveTab('gcs')}
                className={`py-2 px-1 border-b-2 font-medium text-sm ${
                  activeTab === 'gcs'
                    ? 'border-blue-500 text-blue-600'
                    : 'border-transparent text-gray-500 hover:text-gray-700 hover:border-gray-300'
                }`}
              >
                ☁️ Google Cloud Files ({gcsFiles.length})
              </button>
            </nav>
          </div>
        </div>

        {error && (
          <div className="mb-6 p-4 bg-red-50 border border-red-200 rounded-lg">
            <p className="text-red-800">{error}</p>
          </div>
        )}

        {/* Files Grid */}
        <div className="grid gap-4">
          {(activeTab === 'snowflake' ? snowflakeFiles : gcsFiles).length === 0 && !loading ? (
            <div className="text-center py-12">
              <svg className="mx-auto h-16 w-16 text-gray-400 mb-4" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M9 12h6m-6 4h6m2 5H7a2 2 0 01-2-2V5a2 2 0 012-2h5.586a1 1 0 01.707.293l5.414 5.414a1 1 0 01.293.707V19a2 2 0 01-2 2z" />
              </svg>
              <h3 className="text-lg font-medium text-gray-900 mb-2">No files found</h3>
              <p className="text-gray-500">
                {activeTab === 'snowflake' ? 'Upload some files to get started' : 'No files in Google Cloud Storage yet'}
              </p>
            </div>
          ) : (
            (activeTab === 'snowflake' ? snowflakeFiles : gcsFiles).map((file, index) => (
              <div key={index} className="bg-white border border-gray-200 rounded-lg p-6 hover:shadow-md transition-shadow">
                <div className="flex items-center justify-between">
                  <div className="flex items-center space-x-4">
                    <div className={`p-3 rounded-lg ${
                      activeTab === 'snowflake' ? 'bg-blue-100' : 'bg-green-100'
                    }`}>
                      <svg className={`w-6 h-6 ${
                        activeTab === 'snowflake' ? 'text-blue-600' : 'text-green-600'
                      }`} fill="none" stroke="currentColor" viewBox="0 0 24 24">
                        <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M9 12h6m-6 4h6m2 5H7a2 2 0 01-2-2V5a2 2 0 012-2h5.586a1 1 0 01.707.293l5.414 5.414a1 1 0 01.293.707V19a2 2 0 01-2 2z" />
                      </svg>
                    </div>
                    <div>
                      <h3 className="font-medium text-gray-900">{file.name}</h3>
                      <p className="text-sm text-gray-500">{file.formatted_size}</p>
                    </div>
                  </div>
                  
                  <div className="flex space-x-2">
                    {activeTab === 'snowflake' ? (
                      <button
                        onClick={() => handleTransferFile(file.name)}
                        className="px-4 py-2 bg-green-500 text-white rounded-lg hover:bg-green-600 transition-colors"
                      >
                        Transfer to GCS
                      </button>
                    ) : (
                      <button className="px-4 py-2 bg-blue-500 text-white rounded-lg hover:bg-blue-600 transition-colors">
                        Download from GCS
                      </button>
                    )}
                    <button className="px-4 py-2 text-gray-600 border border-gray-300 rounded-lg hover:bg-gray-50 transition-colors">
                      View Details
                    </button>
                  </div>
                </div>
              </div>
            ))
          )}
        </div>

        {/* Statistics */}
        {(snowflakeFiles.length > 0 || gcsFiles.length > 0) && (
          <div className="mt-8 grid grid-cols-1 md:grid-cols-4 gap-4">
            <div className="bg-blue-50 p-4 rounded-lg">
              <h4 className="font-medium text-blue-900">Snowflake Files</h4>
              <p className="text-2xl font-bold text-blue-600">{snowflakeFiles.length}</p>
            </div>
            <div className="bg-green-50 p-4 rounded-lg">
              <h4 className="font-medium text-green-900">GCS Files</h4>
              <p className="text-2xl font-bold text-green-600">{gcsFiles.length}</p>
            </div>
            <div className="bg-yellow-50 p-4 rounded-lg">
              <h4 className="font-medium text-yellow-900">Sync Status</h4>
              <p className="text-2xl font-bold text-yellow-600">
                {Math.min(snowflakeFiles.length, gcsFiles.length)}/{snowflakeFiles.length}
              </p>
            </div>
            <div className="bg-purple-50 p-4 rounded-lg">
              <h4 className="font-medium text-purple-900">Total Size</h4>
              <p className="text-2xl font-bold text-purple-600">
                {((snowflakeFiles.reduce((acc, file) => acc + file.size, 0) + gcsFiles.reduce((acc, file) => acc + file.size, 0)) / 1024 / 1024).toFixed(2)} MB
              </p>
            </div>
          </div>
        )}
      </div>
    </div>
  );
};

export default FileList;