'use client';

import React, { useState } from 'react';
import Header from '@/components/Header/Header';
import Chat from '@/components/Chat/Chat';
import AdvisorConsole from '@/components/AdvisorConsole/AdvisorConsole';
import Workflow from '@/components/Workflow/Workflow';
import AuditLogs from '@/components/AuditLogs/AuditLogs';
import styles from './page.module.css';

export default function Home() {
  const [currentView, setCurrentView] = useState('chat');
  const [language, setLanguage] = useState<'EN' | 'FR'>('EN');
  const [activeSessionId, setActiveSessionId] = useState<string | null>(null);

  const handleWorkflowUpdate = (sessionId: string) => {
    setActiveSessionId(sessionId);
  };

  const renderView = () => {
    switch (currentView) {
      case 'chat':
        return <Chat language={language} onWorkflowUpdate={handleWorkflowUpdate} />;
      case 'advisor':
        return <AdvisorConsole language={language} />;
      case 'workflow':
        return <Workflow language={language} sessionId={activeSessionId || undefined} />;
      case 'audit':
        return <AuditLogs language={language} />;
      default:
        return <Chat language={language} onWorkflowUpdate={handleWorkflowUpdate} />;
    }
  };

  return (
    <main className={styles.main}>
      <Header
        currentView={currentView}
        onViewChange={setCurrentView}
        language={language}
        onLanguageChange={setLanguage}
      />

      <div className={styles.content}>
        {renderView()}
      </div>

      {/* Quick Help Footer */}
      <footer className={styles.footer}>
        <div className={styles.footerContent}>
          <div className={styles.footerBranding}>
            <span className={styles.footerLogo}>🛫 Air Canada</span>
            <span className={styles.footerText}>
              {language === 'FR'
                ? 'Assistant RH IA - Démonstration POC'
                : 'HR AI Assistant - POC Demo'}
            </span>
          </div>
          <div className={styles.footerLinks}>
            <a href="#" className={styles.footerLink}>
              {language === 'FR' ? 'Aide' : 'Help'}
            </a>
            <a href="#" className={styles.footerLink}>
              {language === 'FR' ? 'Politique de confidentialité' : 'Privacy Policy'}
            </a>
            <a href="#" className={styles.footerLink}>
              {language === 'FR' ? 'Conditions d\'utilisation' : 'Terms of Use'}
            </a>
          </div>
        </div>
      </footer>
    </main>
  );
}
