import React, { useState } from 'react';
import { Outlet } from 'react-router-dom';
import Header from '../components/Header';
import Sidebar from '../components/Sidebar';
import ChatAssistant from '../components/ChatAssistant';

interface AppLayoutProps {
  children?: React.ReactNode;
}

const AppLayout: React.FC<AppLayoutProps> = ({ children }) => {
  const [chatOpen, setChatOpen] = useState(false);

  return (
    <div className="min-h-screen bg-gray-50 dark:bg-gray-950">
      <Header />
      <div className="flex">
        <Sidebar onToggleChat={() => setChatOpen((v) => !v)} />
        <main className="flex-1 p-6 ml-64">
          <div className="max-w-7xl mx-auto">
            {children || <Outlet />}
          </div>
        </main>
      </div>
      <ChatAssistant open={chatOpen} onClose={() => setChatOpen(false)} />
    </div>
  );
};

export default AppLayout;