'use client';

import React from 'react';
import styles from './Header.module.css';

interface HeaderProps {
    currentView: string;
    onViewChange: (view: string) => void;
    language: 'EN' | 'FR';
    onLanguageChange: (lang: 'EN' | 'FR') => void;
}

export default function Header({
    currentView,
    onViewChange,
    language,
    onLanguageChange,
}: HeaderProps) {
    const navItems = [
        {
            id: 'chat',
            label: language === 'FR' ? 'Chat' : 'Chat',
            icon: (
                <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round">
                    <path d="M21 15a2 2 0 0 1-2 2H7l-4 4V5a2 2 0 0 1 2-2h14a2 2 0 0 1 2 2z" />
                </svg>
            )
        },
        {
            id: 'advisor',
            label: language === 'FR' ? 'Console' : 'Advisor',
            icon: (
                <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round">
                    <path d="M17 21v-2a4 4 0 0 0-4-4H5a4 4 0 0 0-4 4v2" />
                    <circle cx="9" cy="7" r="4" />
                    <path d="M23 21v-2a4 4 0 0 0-3-3.87" />
                    <path d="M16 3.13a4 4 0 0 1 0 7.75" />
                </svg>
            )
        },
        {
            id: 'workflow',
            label: language === 'FR' ? 'Flux' : 'Workflow',
            icon: (
                <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round">
                    <polyline points="22 12 18 12 15 21 9 3 6 12 2 12" />
                </svg>
            )
        },
        {
            id: 'audit',
            label: language === 'FR' ? 'Audit' : 'Audit',
            icon: (
                <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round">
                    <path d="M14 2H6a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V8z" />
                    <polyline points="14 2 14 8 20 8" />
                    <line x1="16" y1="13" x2="8" y2="13" />
                    <line x1="16" y1="17" x2="8" y2="17" />
                    <polyline points="10 9 9 9 8 9" />
                </svg>
            )
        },
    ];

    return (
        <header className={styles.header}>
            <div className={styles.headerContainer}>
                <div className={styles.headerLogo}>
                    <div className={styles.logoIcon}>AC</div>
                    <div className={styles.logoText}>
                        <span className={styles.logoTitle}>Air Canada</span>
                        <span className={styles.logoSubtitle}>
                            {language === 'FR' ? 'Assistant RH' : 'HR Assistant'}
                        </span>
                    </div>
                </div>

                <nav className={styles.headerNav}>
                    {navItems.map((item) => (
                        <button
                            key={item.id}
                            className={`${styles.navLink} ${currentView === item.id ? styles.active : ''}`}
                            onClick={() => onViewChange(item.id)}
                        >
                            <span className={styles.navIcon}>{item.icon}</span>
                            <span className={styles.navLabel}>{item.label}</span>
                        </button>
                    ))}
                </nav>

                <div className={styles.headerActions}>
                    <div className={styles.languageToggle}>
                        <button
                            className={`${styles.langBtn} ${language === 'EN' ? styles.active : ''}`}
                            onClick={() => onLanguageChange('EN')}
                        >
                            EN
                        </button>
                        <button
                            className={`${styles.langBtn} ${language === 'FR' ? styles.active : ''}`}
                            onClick={() => onLanguageChange('FR')}
                        >
                            FR
                        </button>
                    </div>
                    <div className={styles.statusIndicator}>
                        <span className={styles.statusDot}></span>
                        <span>{language === 'FR' ? 'En ligne' : 'Online'}</span>
                    </div>
                </div>
            </div>
        </header>
    );
}
