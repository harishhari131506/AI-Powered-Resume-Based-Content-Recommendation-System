/**
 * Navigation Component
 * Top navigation bar with logo and branding
 */
import React from 'react';
import { FiCpu, FiGithub } from 'react-icons/fi';

const Navigation = () => {
  return (
    <nav className="w-full bg-black/20 backdrop-blur-lg border-b border-white/10">
      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
        <div className="flex items-center justify-between h-16">
          {/* Logo */}
          <div className="flex items-center space-x-3">
            <div className="p-2 bg-gradient-to-br from-cyan-500 to-purple-500 rounded-lg">
              <FiCpu className="text-2xl text-white" />
            </div>
            <div>
              <h1 className="text-xl font-bold gradient-text">
                AI Content Curator
              </h1>
              <p className="text-xs text-gray-400">
                Powered by Multi-Agent AI
              </p>
            </div>
          </div>

          {/* Right side */}
          <div className="flex items-center space-x-4">
            <a
              href="https://github.com"
              target="_blank"
              rel="noopener noreferrer"
              className="p-2 hover:bg-white/10 rounded-lg transition-colors"
              title="View on GitHub"
            >
              <FiGithub className="text-xl text-gray-300 hover:text-white" />
            </a>
          </div>
        </div>
      </div>
    </nav>
  );
};

export default Navigation;

