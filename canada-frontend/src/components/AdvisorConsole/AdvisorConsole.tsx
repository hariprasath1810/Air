'use client';

import React, { useState, useEffect } from 'react';
import styles from './AdvisorConsole.module.css';
import { apiService, PendingRequest } from '@/lib/api';

interface AdvisorConsoleProps {
    language: 'EN' | 'FR';
}

// Mock data for demo
const mockPendingRequests: PendingRequest[] = [
    {
        request_id: 'AR-DEMO001',
        employee_id: 'AC12345',
        employee_name: 'Sarah Chen',
        request_type: 'absence',
        date: '2026-01-05',
        reason: 'sick',
        ai_recommendation: 'Approve with review',
        confidence_score: 0.65,
        escalation_reason: 'High absence frequency this month (3rd absence)',
        transcript: [
            { role: 'user', content: "I'm not feeling well and can't come to work today." },
            { role: 'assistant', content: "I understand. I'll process your sick leave request for today. Could you confirm this is for January 5, 2026?" },
            { role: 'user', content: 'Yes, that\'s correct.' },
        ],
        created_at: '2026-01-05T08:30:00',
    },
    {
        request_id: 'AR-DEMO002',
        employee_id: 'AC12346',
        employee_name: 'Jean-Pierre Dubois',
        request_type: 'absence',
        date: '2026-01-06',
        reason: 'personal',
        ai_recommendation: 'Manual review required',
        confidence_score: 0.45,
        escalation_reason: 'Short notice for critical position (Pilot)',
        transcript: [
            { role: 'user', content: 'Je dois prendre un jour de congé demain pour des raisons personnelles.' },
            { role: 'assistant', content: 'Je comprends. Comme pilote, cette demande nécessite une approbation spéciale en raison du court préavis.' },
        ],
        created_at: '2026-01-05T10:15:00',
    },
];

export default function AdvisorConsole({ language }: AdvisorConsoleProps) {
    const [requests, setRequests] = useState<PendingRequest[]>([]);
    const [selectedRequest, setSelectedRequest] = useState<PendingRequest | null>(null);
    const [notes, setNotes] = useState('');
    const [isLoading, setIsLoading] = useState(true);
    const [actionLoading, setActionLoading] = useState(false);

    useEffect(() => {
        loadPendingRequests();
    }, []);

    const loadPendingRequests = async () => {
        setIsLoading(true);
        try {
            const data = await apiService.getPendingRequests();
            setRequests(data.length > 0 ? data : mockPendingRequests);
        } catch (error) {
            console.error('Failed to load requests:', error);
            setRequests(mockPendingRequests);
        } finally {
            setIsLoading(false);
        }
    };

    const handleAction = async (action: 'approve' | 'reject') => {
        if (!selectedRequest) return;

        setActionLoading(true);
        try {
            if (action === 'approve') {
                await apiService.approveRequest(selectedRequest.request_id, 'ADV001', notes);
            } else {
                await apiService.rejectRequest(selectedRequest.request_id, 'ADV001', notes);
            }

            // Remove from list
            setRequests((prev) => prev.filter((r) => r.request_id !== selectedRequest.request_id));
            setSelectedRequest(null);
            setNotes('');
        } catch (error) {
            console.error('Action failed:', error);
            // For demo, still remove from list
            setRequests((prev) => prev.filter((r) => r.request_id !== selectedRequest.request_id));
            setSelectedRequest(null);
            setNotes('');
        } finally {
            setActionLoading(false);
        }
    };

    const formatDate = (dateStr: string) => {
        const date = new Date(dateStr);
        return date.toLocaleDateString(language === 'FR' ? 'fr-CA' : 'en-CA', {
            weekday: 'short',
            month: 'short',
            day: 'numeric',
        });
    };

    const formatTime = (dateStr: string) => {
        const date = new Date(dateStr);
        return date.toLocaleTimeString(language === 'FR' ? 'fr-CA' : 'en-CA', {
            hour: '2-digit',
            minute: '2-digit',
        });
    };

    const reasonLabels: Record<string, { en: string; fr: string }> = {
        sick: { en: 'Sick Leave', fr: 'Congé maladie' },
        personal: { en: 'Personal Day', fr: 'Jour personnel' },
        family_emergency: { en: 'Family Emergency', fr: 'Urgence familiale' },
        bereavement: { en: 'Bereavement', fr: 'Deuil' },
        other: { en: 'Other', fr: 'Autre' },
    };

    return (
        <div className={styles.advisorContainer}>
            {/* Requests List */}
            <div className={styles.requestsList}>
                <div className={styles.listHeader}>
                    <h3>{language === 'FR' ? 'Demandes en attente' : 'Pending Requests'}</h3>
                    <p>
                        {requests.length}{' '}
                        {language === 'FR'
                            ? 'demande(s) nécessitant une révision'
                            : 'request(s) requiring review'}
                    </p>
                </div>

                <div className={styles.listContent}>
                    {isLoading ? (
                        <div className={styles.emptyState}>
                            <p>{language === 'FR' ? 'Chargement...' : 'Loading...'}</p>
                        </div>
                    ) : requests.length === 0 ? (
                        <div className={styles.emptyState}>
                            <div className="icon">✅</div>
                            <h3>{language === 'FR' ? 'Tout est à jour' : 'All Caught Up'}</h3>
                            <p>
                                {language === 'FR'
                                    ? 'Aucune demande en attente de révision.'
                                    : 'No pending requests to review.'}
                            </p>
                        </div>
                    ) : (
                        requests.map((request) => (
                            <div
                                key={request.request_id}
                                className={`${styles.requestCard} ${selectedRequest?.request_id === request.request_id ? styles.selected : ''
                                    }`}
                                onClick={() => setSelectedRequest(request)}
                            >
                                <div className={styles.requestCardHeader}>
                                    <span className={styles.employeeName}>{request.employee_name}</span>
                                    <span className={`${styles.requestBadge} ${styles.escalated}`}>
                                        {language === 'FR' ? 'Escaladé' : 'Escalated'}
                                    </span>
                                </div>
                                <div className={styles.requestInfo}>
                                    <span className={styles.requestReason}>
                                        {reasonLabels[request.reason]?.[language.toLowerCase() as 'en' | 'fr'] || request.reason}
                                    </span>
                                    <span>📅 {formatDate(request.date)}</span>
                                    <span>🕐 {formatTime(request.created_at)}</span>
                                </div>
                            </div>
                        ))
                    )}
                </div>

                <div className={styles.statsBar}>
                    <div className={styles.stat}>
                        <span className={styles.statValue}>{requests.length}</span>
                        <span className={styles.statLabel}>{language === 'FR' ? 'En attente' : 'Pending'}</span>
                    </div>
                    <div className={styles.stat}>
                        <span className={styles.statValue}>75%</span>
                        <span className={styles.statLabel}>{language === 'FR' ? 'Auto.' : 'Auto Rate'}</span>
                    </div>
                    <div className={styles.stat}>
                        <span className={styles.statValue}>~15m</span>
                        <span className={styles.statLabel}>{language === 'FR' ? 'Moy.' : 'Avg Time'}</span>
                    </div>
                </div>
            </div>

            {/* Detail Panel */}
            <div className={styles.detailPanel}>
                {selectedRequest ? (
                    <>
                        <div className={styles.detailHeader}>
                            <h3>
                                {language === 'FR' ? 'Demande ' : 'Request '}{selectedRequest.request_id}
                            </h3>
                            <div className={styles.detailMeta}>
                                <span>👤 {selectedRequest.employee_name}</span>
                                <span>📋 {selectedRequest.employee_id}</span>
                                <span>📅 {formatDate(selectedRequest.date)}</span>
                            </div>
                        </div>

                        <div className={styles.detailContent}>
                            {/* Request Info */}
                            <div className={styles.detailSection}>
                                <h4>📄 {language === 'FR' ? 'Détails de la demande' : 'Request Details'}</h4>
                                <div className={styles.infoGrid}>
                                    <div className={styles.infoItem}>
                                        <span className={styles.infoLabel}>{language === 'FR' ? 'Type' : 'Type'}</span>
                                        <span className={styles.infoValue}>
                                            {reasonLabels[selectedRequest.reason]?.[language.toLowerCase() as 'en' | 'fr'] || selectedRequest.reason}
                                        </span>
                                    </div>
                                    <div className={styles.infoItem}>
                                        <span className={styles.infoLabel}>{language === 'FR' ? 'Date' : 'Date'}</span>
                                        <span className={styles.infoValue}>{formatDate(selectedRequest.date)}</span>
                                    </div>
                                    <div className={styles.infoItem}>
                                        <span className={styles.infoLabel}>{language === 'FR' ? 'Soumis' : 'Submitted'}</span>
                                        <span className={styles.infoValue}>
                                            {formatDate(selectedRequest.created_at)} {formatTime(selectedRequest.created_at)}
                                        </span>
                                    </div>
                                    <div className={styles.infoItem}>
                                        <span className={styles.infoLabel}>{language === 'FR' ? 'Raison d\'escalade' : 'Escalation Reason'}</span>
                                        <span className={styles.infoValue}>{selectedRequest.escalation_reason}</span>
                                    </div>
                                </div>
                            </div>

                            {/* AI Recommendation */}
                            <div className={styles.detailSection}>
                                <h4>🤖 {language === 'FR' ? 'Recommandation IA' : 'AI Recommendation'}</h4>
                                <div className={styles.aiRecommendation}>
                                    <h5>
                                        {selectedRequest.confidence_score >= 0.5 ? '✅' : '⚠️'} {selectedRequest.ai_recommendation}
                                    </h5>
                                    <p>
                                        {language === 'FR'
                                            ? `Basé sur l'analyse des politiques et de l'historique de l'employé, l'IA recommande ${selectedRequest.confidence_score >= 0.5 ? 'l\'approbation' : 'une révision manuelle'}.`
                                            : `Based on policy analysis and employee history, AI recommends ${selectedRequest.confidence_score >= 0.5 ? 'approval' : 'manual review'}.`}
                                    </p>
                                    <div className={styles.confidenceBar}>
                                        <div className={styles.confidenceLabel}>
                                            <span>{language === 'FR' ? 'Confiance' : 'Confidence'}</span>
                                            <span>{Math.round(selectedRequest.confidence_score * 100)}%</span>
                                        </div>
                                        <div className={styles.confidenceTrack}>
                                            <div
                                                className={styles.confidenceFill}
                                                style={{ width: `${selectedRequest.confidence_score * 100}%` }}
                                            />
                                        </div>
                                    </div>
                                </div>
                            </div>

                            {/* Transcript */}
                            <div className={styles.detailSection}>
                                <h4>💬 {language === 'FR' ? 'Transcription' : 'Conversation Transcript'}</h4>
                                <div className={styles.transcript}>
                                    {selectedRequest.transcript.map((msg, idx) => (
                                        <div
                                            key={idx}
                                            className={`${styles.transcriptMessage} ${styles[msg.role]}`}
                                        >
                                            <div className={styles.transcriptRole}>
                                                {msg.role === 'user'
                                                    ? (language === 'FR' ? 'Employé' : 'Employee')
                                                    : (language === 'FR' ? 'Assistant IA' : 'AI Assistant')}
                                            </div>
                                            {msg.content}
                                        </div>
                                    ))}
                                </div>
                            </div>
                        </div>

                        <div className={styles.detailActions}>
                            <textarea
                                className={styles.notesInput}
                                placeholder={
                                    language === 'FR'
                                        ? 'Ajouter des notes (optionnel)...'
                                        : 'Add notes (optional)...'
                                }
                                value={notes}
                                onChange={(e) => setNotes(e.target.value)}
                            />
                            <div className={styles.actionButtons}>
                                <button
                                    className="btn btn-success"
                                    onClick={() => handleAction('approve')}
                                    disabled={actionLoading}
                                >
                                    ✓ {language === 'FR' ? 'Approuver' : 'Approve'}
                                </button>
                                <button
                                    className="btn btn-danger"
                                    onClick={() => handleAction('reject')}
                                    disabled={actionLoading}
                                >
                                    ✕ {language === 'FR' ? 'Rejeter' : 'Reject'}
                                </button>
                            </div>
                        </div>
                    </>
                ) : (
                    <div className={styles.emptyState}>
                        <div className="icon">👈</div>
                        <h3>{language === 'FR' ? 'Sélectionner une demande' : 'Select a Request'}</h3>
                        <p>
                            {language === 'FR'
                                ? 'Choisissez une demande dans la liste pour voir les détails et prendre une action.'
                                : 'Choose a request from the list to view details and take action.'}
                        </p>
                    </div>
                )}
            </div>
        </div>
    );
}
