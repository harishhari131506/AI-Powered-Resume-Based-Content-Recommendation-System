/**
 * Recommendations Component
 * Displays curated content recommendations with interactive features
 */
import React, { useState } from 'react';
import { 
  FiThumbsUp, 
  FiThumbsDown, 
  FiBookmark, 
  FiExternalLink,
  FiVideo,
  FiFileText,
  FiStar,
  FiClock
} from 'react-icons/fi';
import { toast } from 'react-toastify';
import { submitFeedback } from '../api/client';

const RecommendationCard = ({ recommendation, onFeedback }) => {
  const [feedback, setFeedback] = useState(null);
  const [isSubmitting, setIsSubmitting] = useState(false);

  const handleFeedback = async (action) => {
    if (isSubmitting) return;
    
    setIsSubmitting(true);
    try {
      await submitFeedback(recommendation.id, action);
      setFeedback(action);
      
      const messages = {
        like: '👍 Thanks for the feedback!',
        dislike: '👎 We\'ll improve our recommendations',
        save: '📌 Saved to your collection'
      };
      toast.success(messages[action]);
      onFeedback(recommendation.id, action);
    } catch (error) {
      toast.error('Failed to submit feedback');
      console.error('Feedback error:', error);
    } finally {
      setIsSubmitting(false);
    }
  };

  const isVideo = recommendation.source === 'video';

  return (
    <div className="glass-card p-6 space-y-4 hover:scale-[1.02] transition-all duration-300 group">
      {/* Header */}
      <div className="flex items-start justify-between">
        <div className="flex items-center space-x-3">
          <div className={`p-3 rounded-lg ${isVideo ? 'bg-red-500/20' : 'bg-blue-500/20'}`}>
            {isVideo ? (
              <FiVideo className="text-2xl text-red-400" />
            ) : (
              <FiFileText className="text-2xl text-blue-400" />
            )}
          </div>
          <div>
            <span className="text-xs font-medium text-gray-400 uppercase tracking-wide">
              {recommendation.source_type || (isVideo ? 'Video' : 'Article')}
            </span>
            <div className="flex items-center space-x-2 mt-1">
              <FiStar className="text-yellow-400" />
              <span className="font-semibold text-yellow-400">
                {recommendation.score?.toFixed(1) || 'N/A'}
              </span>
            </div>
          </div>
        </div>

        <span className="text-xs bg-purple-500/20 text-purple-300 px-3 py-1 rounded-full font-medium">
          #{recommendation.rank}
        </span>
      </div>

      {/* Title */}
      <h3 className="text-xl font-bold text-white group-hover:text-cyan-400 transition-colors line-clamp-2">
        {recommendation.title}
      </h3>

      {/* Summary */}
      {recommendation.summary && (
        <p className="text-gray-300 text-sm line-clamp-3">
          {recommendation.summary}
        </p>
      )}

      {/* Why Recommended */}
      {recommendation.why_recommended && (
        <div className="bg-white/5 rounded-lg p-3 border-l-4 border-cyan-400">
          <p className="text-xs text-gray-400 mb-1 font-medium">Why recommended:</p>
          <p className="text-sm text-gray-300">
            {recommendation.why_recommended}
          </p>
        </div>
      )}

      {/* Actions */}
      <div className="flex items-center justify-between pt-4 border-t border-white/10">
        <a
          href={recommendation.url}
          target="_blank"
          rel="noopener noreferrer"
          className="btn-primary flex items-center space-x-2 text-sm py-2 px-4"
        >
          <span>Read More</span>
          <FiExternalLink />
        </a>

        <div className="flex items-center space-x-2">
          <button
            onClick={() => handleFeedback('like')}
            disabled={isSubmitting}
            className={`p-2 rounded-lg transition-all ${
              feedback === 'like'
                ? 'bg-green-500/30 text-green-400'
                : 'bg-white/5 hover:bg-green-500/20 text-gray-400 hover:text-green-400'
            }`}
            title="Like"
          >
            <FiThumbsUp className={feedback === 'like' ? 'scale-125' : ''} />
          </button>

          <button
            onClick={() => handleFeedback('dislike')}
            disabled={isSubmitting}
            className={`p-2 rounded-lg transition-all ${
              feedback === 'dislike'
                ? 'bg-red-500/30 text-red-400'
                : 'bg-white/5 hover:bg-red-500/20 text-gray-400 hover:text-red-400'
            }`}
            title="Dislike"
          >
            <FiThumbsDown className={feedback === 'dislike' ? 'scale-125' : ''} />
          </button>

          <button
            onClick={() => handleFeedback('save')}
            disabled={isSubmitting}
            className={`p-2 rounded-lg transition-all ${
              feedback === 'save'
                ? 'bg-purple-500/30 text-purple-400'
                : 'bg-white/5 hover:bg-purple-500/20 text-gray-400 hover:text-purple-400'
            }`}
            title="Save"
          >
            <FiBookmark className={feedback === 'save' ? 'scale-125' : ''} />
          </button>
        </div>
      </div>
    </div>
  );
};

const LoadingSkeleton = () => {
  return (
    <div className="glass-card p-6 space-y-4 animate-pulse">
      <div className="flex items-start justify-between">
        <div className="flex items-center space-x-3">
          <div className="w-12 h-12 bg-white/10 rounded-lg"></div>
          <div className="space-y-2">
            <div className="w-20 h-3 bg-white/10 rounded"></div>
            <div className="w-16 h-4 bg-white/10 rounded"></div>
          </div>
        </div>
        <div className="w-8 h-6 bg-white/10 rounded-full"></div>
      </div>
      <div className="w-full h-6 bg-white/10 rounded"></div>
      <div className="w-3/4 h-6 bg-white/10 rounded"></div>
      <div className="space-y-2">
        <div className="w-full h-4 bg-white/10 rounded"></div>
        <div className="w-5/6 h-4 bg-white/10 rounded"></div>
      </div>
    </div>
  );
};

const Recommendations = ({ recommendations, isLoading, processingTime, agentLogs }) => {
  const [feedbacks, setFeedbacks] = useState({});

  const handleFeedback = (id, action) => {
    setFeedbacks(prev => ({ ...prev, [id]: action }));
  };

  if (isLoading) {
    return (
      <div className="w-full max-w-6xl mx-auto space-y-6 animate-fade-in">
        <div className="text-center space-y-4">
          <div className="mx-auto w-16 h-16 border-4 border-cyan-400 border-t-transparent rounded-full animate-spin"></div>
          <h2 className="text-3xl font-bold gradient-text">
            AI Agents Working...
          </h2>
          <p className="text-gray-300">
            Analyzing your skills, searching content, evaluating quality, and curating recommendations
          </p>
        </div>

        <div className="grid grid-cols-1 md:grid-cols-2 gap-6 mt-8">
          {[1, 2, 3, 4].map((i) => (
            <LoadingSkeleton key={i} />
          ))}
        </div>
      </div>
    );
  }

  if (!recommendations || recommendations.length === 0) {
    return (
      <div className="w-full max-w-4xl mx-auto text-center space-y-4 glass-card p-12">
        <div className="text-6xl mb-4">📚</div>
        <h2 className="text-3xl font-bold gradient-text">No Recommendations Yet</h2>
        <p className="text-gray-300">
          Upload your resume to get personalized content recommendations
        </p>
      </div>
    );
  }

  return (
    <div className="w-full max-w-6xl mx-auto space-y-6 animate-fade-in">
      {/* Header */}
      <div className="text-center space-y-2">
        <h2 className="text-4xl font-bold gradient-text">
          Your Personalized Recommendations
        </h2>
        <p className="text-gray-300">
          Curated by AI based on your skills and interests
        </p>
        {processingTime && (
          <div className="flex items-center justify-center space-x-2 text-sm text-gray-400">
            <FiClock />
            <span>Generated in {processingTime}s</span>
          </div>
        )}
      </div>

      {/* Agent Logs Summary */}
      {agentLogs && (
        <div className="glass-card p-4 bg-white/5">
          <details className="cursor-pointer">
            <summary className="text-sm font-medium text-gray-300 hover:text-white transition-colors">
              🤖 AI Pipeline Details
            </summary>
            <div className="mt-3 space-y-2 text-xs text-gray-400">
              {agentLogs.content_finder && (
                <p>✅ Content Finder: Found {agentLogs.content_finder.total_items_found} items</p>
              )}
              {agentLogs.evaluator && (
                <p>✅ Evaluator: Scored {agentLogs.evaluator.total_evaluated} items (avg: {agentLogs.evaluator.average_score?.toFixed(2)})</p>
              )}
              {agentLogs.curator && (
                <p>✅ Curator: Selected {agentLogs.curator.total_curated} top recommendations</p>
              )}
              {agentLogs.retry_performed && (
                <p>🔄 Self-correction: Improved results with alternative queries</p>
              )}
            </div>
          </details>
        </div>
      )}

      {/* Recommendations Grid */}
      <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
        {recommendations.map((rec) => (
          <RecommendationCard
            key={rec.id}
            recommendation={rec}
            onFeedback={handleFeedback}
          />
        ))}
      </div>

      {/* Footer Stats */}
      <div className="glass-card p-6 text-center">
        <p className="text-gray-300">
          Showing <span className="font-bold text-cyan-400">{recommendations.length}</span> highly relevant recommendations
        </p>
      </div>
    </div>
  );
};

export default Recommendations;

