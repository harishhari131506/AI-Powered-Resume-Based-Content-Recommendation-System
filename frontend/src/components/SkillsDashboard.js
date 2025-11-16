/**
 * SkillsDashboard Component
 * Displays extracted skills and suggested preferences
 */
import React, { useState } from 'react';
import { FiTag, FiPlus, FiX, FiTrendingUp } from 'react-icons/fi';

const SkillsDashboard = ({ skills, suggestedPreferences, onUpdatePreferences }) => {
  const [selectedPreferences, setSelectedPreferences] = useState([]);
  const [customPreference, setCustomPreference] = useState('');
  const [showCustomInput, setShowCustomInput] = useState(false);

  const categorizeSkills = (skills) => {
    const languages = ['Python', 'JavaScript', 'Java', 'TypeScript', 'Go', 'Rust', 'C++', 'C#', 'Ruby', 'PHP', 'Swift', 'Kotlin'];
    const frameworks = ['React', 'Angular', 'Vue', 'Django', 'Flask', 'Spring', 'Node.js', 'Express', 'FastAPI', 'TensorFlow', 'PyTorch', 'Scikit-learn'];
    const tools = ['Docker', 'Kubernetes', 'Git', 'Jenkins', 'GitLab', 'GitHub Actions', 'Terraform', 'Ansible'];
    const cloud = ['AWS', 'Azure', 'GCP', 'Google Cloud', 'Azure Cloud', 'Amazon Web Services'];

    return {
      languages: skills.filter(s => languages.some(l => s.toLowerCase().includes(l.toLowerCase()))),
      frameworks: skills.filter(s => frameworks.some(f => s.toLowerCase().includes(f.toLowerCase()))),
      tools: skills.filter(s => tools.some(t => s.toLowerCase().includes(t.toLowerCase()))),
      cloud: skills.filter(s => cloud.some(c => s.toLowerCase().includes(c.toLowerCase()))),
      other: skills.filter(s => 
        !languages.some(l => s.toLowerCase().includes(l.toLowerCase())) &&
        !frameworks.some(f => s.toLowerCase().includes(f.toLowerCase())) &&
        !tools.some(t => s.toLowerCase().includes(t.toLowerCase())) &&
        !cloud.some(c => s.toLowerCase().includes(c.toLowerCase()))
      ),
    };
  };

  const categorized = categorizeSkills(skills);

  const categoryColors = {
    languages: 'from-blue-500/30 to-blue-600/30 border-blue-400/50',
    frameworks: 'from-purple-500/30 to-purple-600/30 border-purple-400/50',
    tools: 'from-green-500/30 to-green-600/30 border-green-400/50',
    cloud: 'from-orange-500/30 to-orange-600/30 border-orange-400/50',
    other: 'from-gray-500/30 to-gray-600/30 border-gray-400/50',
  };

  const categoryIcons = {
    languages: '💻',
    frameworks: '⚙️',
    tools: '🛠️',
    cloud: '☁️',
    other: '📚',
  };

  const handleTogglePreference = (pref) => {
    setSelectedPreferences(prev => {
      if (prev.includes(pref)) {
        return prev.filter(p => p !== pref);
      } else {
        return [...prev, pref];
      }
    });
  };

  const handleAddCustomPreference = () => {
    if (customPreference.trim()) {
      setSelectedPreferences(prev => [...prev, customPreference.trim()]);
      setCustomPreference('');
      setShowCustomInput(false);
    }
  };

  const handleSavePreferences = () => {
    onUpdatePreferences(selectedPreferences);
  };

  return (
    <div className="w-full max-w-6xl mx-auto space-y-6 animate-fade-in">
      <div className="text-center space-y-2">
        <h2 className="text-4xl font-bold gradient-text">Your Skills Profile</h2>
        <p className="text-gray-300">
          We found {skills.length} technical skills in your resume
        </p>
      </div>

      {/* Skills by Category */}
      <div className="glass-card p-6 space-y-6">
        <h3 className="text-xl font-semibold flex items-center space-x-2">
          <FiTag className="text-cyan-400" />
          <span>Skills by Category</span>
        </h3>

        {Object.entries(categorized).map(([category, skillsList]) => {
          if (skillsList.length === 0) return null;
          
          return (
            <div key={category} className="space-y-3">
              <div className="flex items-center space-x-2">
                <span className="text-2xl">{categoryIcons[category]}</span>
                <h4 className="font-medium capitalize text-lg">{category}</h4>
                <span className="text-sm text-gray-400">({skillsList.length})</span>
              </div>
              <div className="flex flex-wrap gap-2">
                {skillsList.map((skill, idx) => (
                  <span
                    key={idx}
                    className={`inline-block bg-gradient-to-r ${categoryColors[category]} 
                             px-4 py-2 rounded-full text-sm font-medium border backdrop-blur-sm
                             transform hover:scale-105 transition-transform duration-200`}
                  >
                    {skill}
                  </span>
                ))}
              </div>
            </div>
          );
        })}
      </div>

      {/* Suggested Preferences */}
      {suggestedPreferences && suggestedPreferences.length > 0 && (
        <div className="glass-card p-6 space-y-4">
          <div className="flex items-center justify-between">
            <h3 className="text-xl font-semibold flex items-center space-x-2">
              <FiTrendingUp className="text-purple-400" />
              <span>Recommended Content Preferences</span>
            </h3>
            {selectedPreferences.length > 0 && (
              <button
                onClick={handleSavePreferences}
                className="btn-primary text-sm py-2 px-4"
              >
                Save Preferences ({selectedPreferences.length})
              </button>
            )}
          </div>

          <p className="text-sm text-gray-400">
            Select topics you're interested in for personalized recommendations
          </p>

          <div className="flex flex-wrap gap-3">
            {suggestedPreferences.map((pref, idx) => (
              <button
                key={idx}
                onClick={() => handleTogglePreference(pref)}
                className={`px-4 py-2 rounded-lg font-medium text-sm transition-all duration-200
                  ${
                    selectedPreferences.includes(pref)
                      ? 'bg-gradient-to-r from-cyan-500 to-purple-500 text-white scale-105'
                      : 'bg-white/10 hover:bg-white/20 border border-white/30'
                  }`}
              >
                {pref}
              </button>
            ))}

            {/* Custom Preference Input */}
            {showCustomInput ? (
              <div className="flex items-center space-x-2">
                <input
                  type="text"
                  value={customPreference}
                  onChange={(e) => setCustomPreference(e.target.value)}
                  onKeyPress={(e) => e.key === 'Enter' && handleAddCustomPreference()}
                  placeholder="Add custom preference"
                  className="px-3 py-2 bg-white/5 border border-white/30 rounded-lg 
                           focus:outline-none focus:ring-2 focus:ring-cyan-400 text-sm"
                  autoFocus
                />
                <button
                  onClick={handleAddCustomPreference}
                  className="btn-secondary text-sm py-2"
                >
                  Add
                </button>
                <button
                  onClick={() => {
                    setShowCustomInput(false);
                    setCustomPreference('');
                  }}
                  className="p-2 hover:bg-red-500/20 rounded-lg transition-colors"
                >
                  <FiX className="text-red-400" />
                </button>
              </div>
            ) : (
              <button
                onClick={() => setShowCustomInput(true)}
                className="px-4 py-2 border-2 border-dashed border-white/30 rounded-lg
                         hover:border-cyan-400 hover:bg-cyan-500/10 transition-all
                         flex items-center space-x-2 text-sm"
              >
                <FiPlus />
                <span>Add Custom</span>
              </button>
            )}
          </div>

          {/* Selected Preferences */}
          {selectedPreferences.length > 0 && (
            <div className="mt-4 pt-4 border-t border-white/10">
              <p className="text-sm font-medium mb-2">Selected Preferences:</p>
              <div className="flex flex-wrap gap-2">
                {selectedPreferences.map((pref, idx) => (
                  <span
                    key={idx}
                    className="inline-flex items-center space-x-2 bg-gradient-to-r from-cyan-500/20 to-purple-500/20
                             px-3 py-1 rounded-full text-sm border border-cyan-400/50"
                  >
                    <span>{pref}</span>
                    <button
                      onClick={() => handleTogglePreference(pref)}
                      className="hover:text-red-400 transition-colors"
                    >
                      <FiX size={14} />
                    </button>
                  </span>
                ))}
              </div>
            </div>
          )}
        </div>
      )}
    </div>
  );
};

export default SkillsDashboard;

