/**
 * Main App Component
 * Orchestrates the entire application flow
 */
import React, { useState } from 'react';
import { ToastContainer, toast } from 'react-toastify';
import 'react-toastify/dist/ReactToastify.css';
import { FiArrowRight, FiRefreshCw } from 'react-icons/fi';

// Components
import Navigation from './components/Navigation';
import ResumeUpload from './components/ResumeUpload';
import SkillsDashboard from './components/SkillsDashboard';
import Recommendations from './components/Recommendations';

// API
import { uploadResume, getRecommendations, updatePreferences } from './api/client';

function App() {
  const [step, setStep] = useState(1); // 1: Upload, 2: Skills, 3: Recommendations
  const [isLoading, setIsLoading] = useState(false);
  const [isLoadingRecommendations, setIsLoadingRecommendations] = useState(false);

  // Data state
  const [resumeData, setResumeData] = useState(null);
  const [skills, setSkills] = useState([]);
  const [suggestedPreferences, setSuggestedPreferences] = useState([]);
  const [recommendations, setRecommendations] = useState([]);
  const [processingTime, setProcessingTime] = useState(null);
  const [agentLogs, setAgentLogs] = useState(null);

  // Handle resume upload
  const handleUploadSuccess = async (file, preferences) => {
    try {
      const response = await uploadResume(file, preferences);
      
      if (response.success) {
        setResumeData(response);
        setSkills(response.skills || []);
        setSuggestedPreferences(response.suggested_preferences || []);
        
        toast.success(`Successfully extracted ${response.total_skills} skills!`);
        setStep(2); // Move to skills dashboard
      } else {
        toast.error('Failed to process resume');
      }
    } catch (error) {
      const errorMessage = error.response?.data?.detail || 'Failed to upload resume';
      toast.error(errorMessage);
      throw error;
    }
  };

  // Handle preference updates
  const handleUpdatePreferences = async (preferences) => {
    try {
      await updatePreferences(preferences);
      toast.success('Preferences saved! Fetching recommendations...');
      
      // Auto-fetch recommendations
      handleGetRecommendations();
    } catch (error) {
      toast.error('Failed to save preferences');
      console.error('Preference update error:', error);
    }
  };

  // Fetch recommendations
  const handleGetRecommendations = async () => {
    setIsLoadingRecommendations(true);
    setStep(3); // Move to recommendations view
    
    try {
      const response = await getRecommendations();
      
      if (response.success) {
        setRecommendations(response.recommendations || []);
        setProcessingTime(response.processing_time);
        setAgentLogs(response.agent_logs);
        
        toast.success(`Generated ${response.total_recommendations} recommendations!`);
      } else {
        toast.error('Failed to generate recommendations');
      }
    } catch (error) {
      const errorMessage = error.response?.data?.detail || 'Failed to fetch recommendations';
      toast.error(errorMessage);
      console.error('Recommendations error:', error);
      setStep(2); // Go back to skills dashboard
    } finally {
      setIsLoadingRecommendations(false);
    }
  };

  // Reset and start over
  const handleStartOver = () => {
    setStep(1);
    setResumeData(null);
    setSkills([]);
    setSuggestedPreferences([]);
    setRecommendations([]);
    setProcessingTime(null);
    setAgentLogs(null);
  };

  return (
    <div className="min-h-screen">
      <Navigation />

      {/* Main Content */}
      <main className="container mx-auto px-4 py-8">
        {/* Progress Indicator */}
        <div className="max-w-3xl mx-auto mb-12">
          <div className="flex items-center justify-center space-x-4">
            {[1, 2, 3].map((num) => (
              <React.Fragment key={num}>
                <div
                  className={`flex items-center justify-center w-12 h-12 rounded-full font-bold
                    transition-all duration-300 ${
                      step >= num
                        ? 'bg-gradient-to-r from-cyan-500 to-purple-500 text-white scale-110'
                        : 'bg-white/10 text-gray-500'
                    }`}
                >
                  {num}
                </div>
                {num < 3 && (
                  <div
                    className={`w-16 h-1 transition-all duration-300 ${
                      step > num ? 'bg-gradient-to-r from-cyan-500 to-purple-500' : 'bg-white/10'
                    }`}
                  ></div>
                )}
              </React.Fragment>
            ))}
          </div>
          <div className="flex justify-between mt-4 text-sm text-gray-400 max-w-md mx-auto">
            <span className={step === 1 ? 'text-cyan-400 font-medium' : ''}>Upload</span>
            <span className={step === 2 ? 'text-cyan-400 font-medium' : ''}>Skills</span>
            <span className={step === 3 ? 'text-cyan-400 font-medium' : ''}>Recommendations</span>
          </div>
        </div>

        {/* Step Content */}
        <div className="mt-8">
          {/* Step 1: Upload Resume */}
          {step === 1 && (
            <ResumeUpload
              onUploadSuccess={handleUploadSuccess}
              isLoading={isLoading}
              setIsLoading={setIsLoading}
            />
          )}

          {/* Step 2: Skills Dashboard */}
          {step === 2 && (
            <div className="space-y-6">
              <SkillsDashboard
                skills={skills}
                suggestedPreferences={suggestedPreferences}
                onUpdatePreferences={handleUpdatePreferences}
              />

              {/* Action Buttons */}
              <div className="flex items-center justify-center space-x-4">
                <button
                  onClick={handleStartOver}
                  className="btn-secondary flex items-center space-x-2"
                >
                  <FiRefreshCw />
                  <span>Upload New Resume</span>
                </button>
                
                <button
                  onClick={handleGetRecommendations}
                  disabled={isLoadingRecommendations}
                  className="btn-primary flex items-center space-x-2"
                >
                  <span>Get Recommendations</span>
                  <FiArrowRight />
                </button>
              </div>
            </div>
          )}

          {/* Step 3: Recommendations */}
          {step === 3 && (
            <div className="space-y-6">
              <Recommendations
                recommendations={recommendations}
                isLoading={isLoadingRecommendations}
                processingTime={processingTime}
                agentLogs={agentLogs}
              />

              {!isLoadingRecommendations && recommendations.length > 0 && (
                <div className="flex items-center justify-center space-x-4">
                  <button
                    onClick={() => setStep(2)}
                    className="btn-secondary"
                  >
                    ← Back to Skills
                  </button>
                  
                  <button
                    onClick={handleGetRecommendations}
                    className="btn-primary flex items-center space-x-2"
                  >
                    <FiRefreshCw />
                    <span>Refresh Recommendations</span>
                  </button>
                  
                  <button
                    onClick={handleStartOver}
                    className="btn-secondary"
                  >
                    Start Over
                  </button>
                </div>
              )}
            </div>
          )}
        </div>

        {/* Footer */}
        <footer className="mt-16 text-center text-gray-400 text-sm space-y-2">
          <p>
            Powered by Google Gemini AI, ChromaDB, and Multi-Agent Architecture
          </p>
          <p className="text-xs">
            Built with React, FastAPI, and Tailwind CSS
          </p>
        </footer>
      </main>

      {/* Toast Notifications */}
      <ToastContainer
        position="bottom-right"
        autoClose={3000}
        hideProgressBar={false}
        newestOnTop
        closeOnClick
        pauseOnFocusLoss
        draggable
        pauseOnHover
        theme="dark"
      />
    </div>
  );
}

export default App;
