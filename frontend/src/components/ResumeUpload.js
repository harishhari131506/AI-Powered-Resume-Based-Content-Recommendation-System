/**
 * ResumeUpload Component
 * Handles resume PDF upload with drag-and-drop functionality
 */
import React, { useState, useCallback } from 'react';
import { FiUpload, FiFile, FiX } from 'react-icons/fi';
import { toast } from 'react-toastify';

const ResumeUpload = ({ onUploadSuccess, isLoading, setIsLoading }) => {
  const [dragActive, setDragActive] = useState(false);
  const [selectedFile, setSelectedFile] = useState(null);
  const [preferences, setPreferences] = useState('');

  const handleDrag = useCallback((e) => {
    e.preventDefault();
    e.stopPropagation();
    if (e.type === 'dragenter' || e.type === 'dragover') {
      setDragActive(true);
    } else if (e.type === 'dragleave') {
      setDragActive(false);
    }
  }, []);

  const handleDrop = useCallback((e) => {
    e.preventDefault();
    e.stopPropagation();
    setDragActive(false);

    const files = e.dataTransfer.files;
    if (files && files[0]) {
      validateAndSetFile(files[0]);
    }
  }, []);

  const handleFileChange = (e) => {
    const files = e.target.files;
    if (files && files[0]) {
      validateAndSetFile(files[0]);
    }
  };

  const validateAndSetFile = (file) => {
    // Validate file type
    if (!file.name.toLowerCase().endsWith('.pdf')) {
      toast.error('Please upload a PDF file');
      return;
    }

    // Validate file size (max 10MB)
    if (file.size > 10 * 1024 * 1024) {
      toast.error('File size must be less than 10MB');
      return;
    }

    setSelectedFile(file);
    toast.success('File selected! Click Upload to process.');
  };

  const handleRemoveFile = () => {
    setSelectedFile(null);
  };

  const handleSubmit = async () => {
    if (!selectedFile) {
      toast.error('Please select a PDF file first');
      return;
    }

    setIsLoading(true);
    try {
      await onUploadSuccess(selectedFile, preferences);
      setSelectedFile(null);
      setPreferences('');
    } catch (error) {
      console.error('Upload error:', error);
    } finally {
      setIsLoading(false);
    }
  };

  return (
    <div className="w-full max-w-3xl mx-auto space-y-6 animate-fade-in">
      <div className="text-center space-y-2">
        <h2 className="text-4xl font-bold gradient-text">
          Upload Your Resume
        </h2>
        <p className="text-gray-300">
          Let AI analyze your skills and recommend personalized content
        </p>
      </div>

      {/* Drag and Drop Area */}
      <div
        className={`glass-card p-8 transition-all duration-300 ${
          dragActive ? 'border-cyan-400 bg-cyan-500/10 scale-105' : ''
        }`}
        onDragEnter={handleDrag}
        onDragLeave={handleDrag}
        onDragOver={handleDrag}
        onDrop={handleDrop}
      >
        <div className="text-center space-y-4">
          {selectedFile ? (
            <div className="space-y-4">
              <div className="bg-white/5 rounded-lg p-4 flex items-center justify-between">
                <div className="flex items-center space-x-3">
                  <FiFile className="text-3xl text-cyan-400" />
                  <div className="text-left">
                    <p className="font-medium">{selectedFile.name}</p>
                    <p className="text-sm text-gray-400">
                      {(selectedFile.size / 1024).toFixed(2)} KB
                    </p>
                  </div>
                </div>
                <button
                  onClick={handleRemoveFile}
                  className="p-2 hover:bg-red-500/20 rounded-lg transition-colors"
                >
                  <FiX className="text-xl text-red-400" />
                </button>
              </div>
            </div>
          ) : (
            <div className="space-y-4">
              <div className="mx-auto w-24 h-24 bg-gradient-to-br from-cyan-500/20 to-purple-500/20 rounded-full flex items-center justify-center animate-float">
                <FiUpload className="text-5xl text-cyan-400" />
              </div>
              <div>
                <p className="text-xl font-semibold mb-2">
                  Drop your resume here
                </p>
                <p className="text-gray-400 text-sm">
                  or click to browse (PDF only, max 10MB)
                </p>
              </div>
              <input
                type="file"
                id="resume-upload"
                accept=".pdf"
                onChange={handleFileChange}
                className="hidden"
              />
              <label
                htmlFor="resume-upload"
                className="inline-block btn-primary cursor-pointer"
              >
                Select PDF File
              </label>
            </div>
          )}
        </div>
      </div>

      {/* Optional Preferences */}
      <div className="glass-card p-6 space-y-3">
        <label className="block text-sm font-medium text-gray-300">
          Additional Preferences (Optional)
        </label>
        <input
          type="text"
          value={preferences}
          onChange={(e) => setPreferences(e.target.value)}
          placeholder="e.g., Cloud Computing, DevOps, System Design"
          className="w-full px-4 py-3 bg-white/5 border border-white/20 rounded-lg 
                   focus:outline-none focus:ring-2 focus:ring-cyan-400 focus:border-transparent
                   placeholder-gray-500 transition-all"
        />
        <p className="text-xs text-gray-400">
          Comma-separated topics you're interested in learning about
        </p>
      </div>

      {/* Upload Button */}
      {selectedFile && (
        <button
          onClick={handleSubmit}
          disabled={isLoading}
          className={`w-full btn-primary py-4 text-lg font-bold ${
            isLoading ? 'opacity-50 cursor-not-allowed' : ''
          }`}
        >
          {isLoading ? (
            <span className="flex items-center justify-center space-x-2">
              <svg
                className="animate-spin h-5 w-5"
                xmlns="http://www.w3.org/2000/svg"
                fill="none"
                viewBox="0 0 24 24"
              >
                <circle
                  className="opacity-25"
                  cx="12"
                  cy="12"
                  r="10"
                  stroke="currentColor"
                  strokeWidth="4"
                ></circle>
                <path
                  className="opacity-75"
                  fill="currentColor"
                  d="M4 12a8 8 0 018-8V0C5.373 0 0 5.373 0 12h4zm2 5.291A7.962 7.962 0 014 12H0c0 3.042 1.135 5.824 3 7.938l3-2.647z"
                ></path>
              </svg>
              <span>Analyzing Resume...</span>
            </span>
          ) : (
            'Upload & Analyze'
          )}
        </button>
      )}
    </div>
  );
};

export default ResumeUpload;

