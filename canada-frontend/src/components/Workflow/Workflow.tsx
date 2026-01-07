'use client';

import React, { useState } from 'react';
import styles from './Workflow.module.css';

interface WorkflowStep {
    id: string;
    name: string;
    description: string;
    status: 'pending' | 'active' | 'completed' | 'skipped';
    handledBy: 'AI' | 'HUMAN';
}

interface WorkflowProps {
    language: 'EN' | 'FR';
    sessionId?: string;
}

const initialSteps: WorkflowStep[] = [
    { id: 'start', name: 'Start Session', description: 'Employee initiates conversation', status: 'completed', handledBy: 'AI' },
    { id: 'intent', name: 'Identify Intent', description: 'Detect user request type', status: 'completed', handledBy: 'AI' },
    { id: 'collect', name: 'Collect Information', description: 'Gather required details', status: 'completed', handledBy: 'AI' },
    { id: 'validate', name: 'Validate Policy', description: 'Check against HR policies', status: 'active', handledBy: 'AI' },
    { id: 'decision', name: 'Decision', description: 'Approve or escalate', status: 'pending', handledBy: 'AI' },
    { id: 'update', name: 'Update HRIS', description: 'Record in HR system', status: 'pending', handledBy: 'AI' },
    { id: 'confirm', name: 'Confirm', description: 'Send confirmation', status: 'pending', handledBy: 'AI' },
];

const escalatedSteps: WorkflowStep[] = [
    { id: 'start', name: 'Start Session', description: 'Employee initiates conversation', status: 'completed', handledBy: 'AI' },
    { id: 'intent', name: 'Identify Intent', description: 'Detect user request type', status: 'completed', handledBy: 'AI' },
    { id: 'collect', name: 'Collect Information', description: 'Gather required details', status: 'completed', handledBy: 'AI' },
    { id: 'validate', name: 'Validate Policy', description: 'Check against HR policies', status: 'completed', handledBy: 'AI' },
    { id: 'escalate', name: 'Escalate to Advisor', description: 'Forward for human review', status: 'completed', handledBy: 'AI' },
    { id: 'review', name: 'Human Review', description: 'Advisor reviews request', status: 'active', handledBy: 'HUMAN' },
    { id: 'update', name: 'Update HRIS', description: 'Record in HR system', status: 'pending', handledBy: 'HUMAN' },
];

export default function Workflow({ language, sessionId }: WorkflowProps) {
    const [scenario, setScenario] = useState<'auto' | 'escalated'>('auto');
    const [steps, setSteps] = useState<WorkflowStep[]>(initialSteps);
    const [currentStepIndex, setCurrentStepIndex] = useState(3);

    const handleScenarioChange = (newScenario: 'auto' | 'escalated') => {
        setScenario(newScenario);
        if (newScenario === 'escalated') {
            setSteps(escalatedSteps);
            setCurrentStepIndex(5);
        } else {
            setSteps(initialSteps);
            setCurrentStepIndex(3);
        }
    };

    const simulateStep = () => {
        if (currentStepIndex < steps.length - 1) {
            setSteps((prev) =>
                prev.map((step, idx) => {
                    if (idx === currentStepIndex) {
                        return { ...step, status: 'completed' };
                    }
                    if (idx === currentStepIndex + 1) {
                        return { ...step, status: 'active' };
                    }
                    return step;
                })
            );
            setCurrentStepIndex((prev) => prev + 1);
        }
    };

    const resetDemo = () => {
        setSteps(scenario === 'escalated' ? escalatedSteps : initialSteps);
        setCurrentStepIndex(scenario === 'escalated' ? 5 : 3);
    };

    const labels = {
        title: { en: 'Workflow Visualization', fr: 'Visualisation du flux de travail' },
        subtitle: { en: 'See how AI decisions are made step-by-step', fr: 'Voyez comment les décisions IA sont prises étape par étape' },
        aiHandled: { en: 'AI Handled', fr: 'Géré par IA' },
        humanHandled: { en: 'Human Handled', fr: 'Géré par humain' },
        completed: { en: 'Completed', fr: 'Terminé' },
        inProgress: { en: 'In Progress', fr: 'En cours' },
        stepsCompleted: { en: 'Steps Completed', fr: 'Étapes terminées' },
        currentStep: { en: 'Current Step', fr: 'Étape actuelle' },
        handledBy: { en: 'Handled By', fr: 'Géré par' },
        autoApproval: { en: 'Auto-Approval Flow', fr: 'Flux auto-approbation' },
        escalation: { en: 'Escalation Flow', fr: 'Flux d\'escalade' },
        nextStep: { en: 'Next Step', fr: 'Étape suivante' },
        reset: { en: 'Reset', fr: 'Réinitialiser' },
    };

    const l = (key: keyof typeof labels) => labels[key][language.toLowerCase() as 'en' | 'fr'];

    const completedCount = steps.filter((s) => s.status === 'completed').length;
    const currentStep = steps.find((s) => s.status === 'active');

    return (
        <div className={styles.workflowContainer}>
            <div className={styles.workflowHeader}>
                <h2>{l('title')}</h2>
                <p>{l('subtitle')}</p>
            </div>

            <div className={styles.workflowCard}>
                {/* Demo Controls */}
                <div className={styles.demoControls}>
                    <button
                        className={`btn btn-sm ${scenario === 'auto' ? 'btn-primary' : 'btn-outline'}`}
                        onClick={() => handleScenarioChange('auto')}
                    >
                        ✓ {l('autoApproval')}
                    </button>
                    <button
                        className={`btn btn-sm ${scenario === 'escalated' ? 'btn-primary' : 'btn-outline'}`}
                        onClick={() => handleScenarioChange('escalated')}
                    >
                        ⚠️ {l('escalation')}
                    </button>
                    <button className="btn btn-sm btn-outline" onClick={simulateStep}>
                        ▶ {l('nextStep')}
                    </button>
                    <button className="btn btn-sm btn-outline" onClick={resetDemo}>
                        ↺ {l('reset')}
                    </button>
                </div>

                {/* Workflow Steps */}
                <div className={styles.workflowVisual}>
                    <div className={styles.flowSteps}>
                        {steps.map((step, index) => (
                            <div key={step.id} className={styles.flowStep}>
                                <div className={styles.stepIndicator}>
                                    <div className={`${styles.stepNumber} ${styles[step.status]}`}>
                                        {step.status === 'completed' ? '✓' : index + 1}
                                    </div>
                                    {index < steps.length - 1 && (
                                        <div
                                            className={`${styles.stepConnector} ${step.status === 'completed' ? styles.completed : ''
                                                } ${step.status === 'active' ? styles.active : ''}`}
                                        />
                                    )}
                                </div>

                                <div
                                    className={`${styles.stepContent} ${styles[step.status]} ${step.id === 'decision' || step.id === 'escalate' ? styles.decisionNode : ''
                                        } ${step.id === 'escalate' ? styles.escalated : ''}`}
                                >
                                    <div className={styles.stepHeader}>
                                        <span className={styles.stepName}>{step.name}</span>
                                        <span
                                            className={`${styles.stepBadge} ${step.handledBy === 'AI' ? styles.ai : styles.human
                                                }`}
                                        >
                                            {step.handledBy === 'AI' ? '🤖 AI' : '👤 Human'}
                                        </span>
                                    </div>
                                    <p className={styles.stepDescription}>{step.description}</p>
                                </div>
                            </div>
                        ))}
                    </div>
                </div>

                {/* Legend */}
                <div className={styles.workflowLegend}>
                    <div className={styles.legendItem}>
                        <span className={`${styles.legendDot} ${styles.completed}`}></span>
                        {l('completed')}
                    </div>
                    <div className={styles.legendItem}>
                        <span className={`${styles.legendDot} ${styles.active}`}></span>
                        {l('inProgress')}
                    </div>
                    <div className={styles.legendItem}>
                        <span className={`${styles.legendDot} ${styles.ai}`}></span>
                        {l('aiHandled')}
                    </div>
                    <div className={styles.legendItem}>
                        <span className={`${styles.legendDot} ${styles.human}`}></span>
                        {l('humanHandled')}
                    </div>
                </div>

                {/* Status Summary */}
                <div className={styles.statusSummary}>
                    <div className={styles.summaryCard}>
                        <div className={styles.summaryIcon}>✅</div>
                        <div className={styles.summaryValue}>
                            {completedCount}/{steps.length}
                        </div>
                        <div className={styles.summaryLabel}>{l('stepsCompleted')}</div>
                    </div>
                    <div className={styles.summaryCard}>
                        <div className={styles.summaryIcon}>⏳</div>
                        <div className={styles.summaryValue}>{currentStep?.name || 'Complete'}</div>
                        <div className={styles.summaryLabel}>{l('currentStep')}</div>
                    </div>
                    <div className={styles.summaryCard}>
                        <div className={styles.summaryIcon}>
                            {scenario === 'auto' ? '🤖' : '👤'}
                        </div>
                        <div className={styles.summaryValue}>
                            {scenario === 'auto' ? 'AI' : 'Human'}
                        </div>
                        <div className={styles.summaryLabel}>{l('handledBy')}</div>
                    </div>
                </div>
            </div>
        </div>
    );
}
