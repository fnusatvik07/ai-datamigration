import React from 'react';

const Header: React.FC = () => {
  return (
    <header className="bg-white shadow-sm border-b">
      <div className="container mx-auto px-4 py-6">
        <div className="flex items-center justify-center">
          <div className="flex items-center space-x-6">
            <div className="bg-gradient-to-r from-blue-500 to-purple-600 p-3 rounded-lg">
              <svg className="w-10 h-10 text-white" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M7 16a4 4 0 01-.88-7.903A5 5 0 1115.9 6L16 6a5 5 0 011 9.9M15 13l-3-3m0 0l-3 3m3-3v12" />
              </svg>
            </div>
            <div className="text-center">
              <h1 className="text-4xl font-bold text-gray-900 mb-2">
                AI Data Migration
              </h1>
              <p className="text-lg text-gray-600 mb-1">
                Snowflake to Google Cloud
              </p>
              <p className="text-sm text-blue-600 font-medium">
                AI Agent Driven Migration
              </p>
            </div>
          </div>
          
          <div className="absolute right-4 flex items-center space-x-2 bg-green-50 px-3 py-1 rounded-full">
            <div className="w-2 h-2 bg-green-500 rounded-full"></div>
            <span className="text-sm text-green-700 font-medium">Connected</span>
          </div>
        </div>
      </div>
    </header>
  );
};

export default Header;