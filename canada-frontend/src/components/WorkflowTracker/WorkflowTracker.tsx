'use client';

import React from 'react';
import styles from './WorkflowTracker.module.css';

interface WorkflowStep {
    id: string;
    label: string;
    labelFr: string;
    status: 'pending' | 'active' | 'complete' | 'skipped';
    icon: string;
}

interface WorkflowTrackerProps {
    language: 'EN' | 'FR';
    currentStep?: string;
    workflowType?: 'absence' | 'overtime' | 'training';
}

const absenceWorkflowSteps: WorkflowStep[] = [
    { id: 'identity', label: 'Identity Verified', labelFr: 'Identité Vérifiée', status: 'pending', icon: '🔐' },
    { id: 'capture', label: 'Request Captured', labelFr: 'Demande Capturée', status: 'pending', icon: '📝' },
    { id: 'validate', label: 'Rules Validated', labelFr: 'Règles Validées', status: 'pending', icon: '✅' },
    { id: 'coverage', label: 'Gap Detection', labelFr: 'Détection de Lacunes', status: 'pending', icon: '📊' },
    { id: 'roster', label: 'Roster Updated', labelFr: 'Horaire Mis à Jour', status: 'pending', icon: '📅' },
    { id: 'notify', label: 'Manager Notified', labelFr: 'Gestionnaire Notifié', status: 'pending', icon: '📧' },
    { id: 'audit', label: 'Audit Logged', labelFr: 'Audit Enregistré', status: 'pending', icon: '📋' },
];

export default function WorkflowTracker({ 
    language, 
    currentStep = 'identity',
    workflowType = 'absence' 
}: WorkflowTrackerProps) {
    const steps = absenceWorkflowSteps;
    
    // Update statuses based on current step
    const currentIndex = steps.findIndex(s => s.id === currentStep);
    const stepsWithStatus = steps.map((step, index) => ({
        ...step,
        status: index < currentIndex ? 'complete' as const : 
                index === currentIndex ? 'active' as const : 
                'pending' as const
    }));

    return (
        <div className={styles.tracker}>
            <div className={styles.trackerHeader}>
                <h4>
                    {language === 'FR' ? 'Orchestration en cours' : 'Workflow Orchestration'}
                </h4>
                <span className={styles.trackerBadge}>
                    {workflowType === 'absence' && (language === 'FR' ? 'Signalement d\'absence' : 'Absence Reporting')}
                    {workflowType === 'overtime' && (language === 'FR' ? 'Demande d\'heures supplémentaires' : 'Overtime Request')}
                    {workflowType === 'training' && (language === 'FR' ? 'Reprogrammation de formation' : 'Training Reschedule')}
                </span>
            </div>
            
            <div className={styles.stepsContainer}>
                {stepsWithStatus.map((step, index) => (
                    <div 
                        key={step.id} 
                        className={`${styles.step} ${styles[step.status]}`}
                    >
                        <div className={styles.stepIcon}>
                            {step.status === 'complete' ? '✓' : step.icon}
                        </div>
                        <div className={styles.stepContent}>
                            <span className={styles.stepLabel}>
                                {language === 'FR' ? step.labelFr : step.label}
                            </span>
                            {step.status === 'active' && (
                                <span className={styles.activeIndicator}>
                                    <span className={styles.dot}></span>
                                    {language === 'FR' ? 'En cours...' : 'Processing...'}
                                </span>
                            )}
                        </div>
                        {index < stepsWithStatus.length - 1 && (
                            <div className={`${styles.connector} ${
                                step.status === 'complete' ? styles.connectorComplete : ''
                            }`}></div>
                        )}
                    </div>
                ))}
            </div>

            <div className={styles.trackerFooter}>
                <div className={styles.complianceCheck}>
                    <span className={styles.checkIcon}>🛡️</span>
                    <span className={styles.checkText}>
                        {language === 'FR' 
                            ? 'Vérifications de conformité automatisées' 
                            : 'Automated Compliance Checks'}
                    </span>
                    <span className={styles.checkStatus}>
                        {language === 'FR' ? 'Actif' : 'Active'}
                    </span>
                </div>
                <div className={styles.auditTrail}>
                    <span className={styles.checkIcon}>📋</span>
                    <span className={styles.checkText}>
                        {language === 'FR' 
                            ? 'Journaux d\'audit immuables' 
                            : 'Immutable Audit Logs'}
                    </span>
                    <span className={styles.checkStatus}>
                        {language === 'FR' ? 'Actif' : 'Active'}
                    </span>
                </div>
            </div>
        </div>
    );
}
