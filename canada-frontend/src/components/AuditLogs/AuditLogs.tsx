'use client';

import React, { useState, useEffect } from 'react';
import styles from './AuditLogs.module.css';
import { apiService, AuditLog } from '@/lib/api';

interface AuditLogsProps {
    language: 'EN' | 'FR';
}

// Mock audit logs for demo
const mockLogs: AuditLog[] = [
    {
        log_id: 'LOG-001',
        timestamp: '2026-01-05T21:00:00',
        event_type: 'chat_started',
        employee_id: 'AC12345',
        action: 'Chat session initiated',
        details: { language: 'EN' },
        handled_by: 'AI',
    },
    {
        log_id: 'LOG-002',
        timestamp: '2026-01-05T21:00:15',
        event_type: 'chat_message',
        employee_id: 'AC12345',
        action: 'User message',
        details: { message: "I'm sick and can't come to work today", role: 'user' },
        handled_by: 'AI',
    },
    {
        log_id: 'LOG-003',
        timestamp: '2026-01-05T21:00:16',
        event_type: 'intent_detected',
        employee_id: 'AC12345',
        action: 'Intent detected: absence_report',
        details: { intent: 'absence_report', confidence: 0.95, extracted_data: { reason: 'sick' } },
        handled_by: 'AI',
        decision_reason: "AI detected intent 'absence_report' with 95% confidence",
    },
    {
        log_id: 'LOG-004',
        timestamp: '2026-01-05T21:00:20',
        event_type: 'policy_validated',
        employee_id: 'AC12345',
        action: 'Policy validation completed',
        details: { result: 'approved', confidence: 0.85 },
        handled_by: 'AI',
        decision_reason: 'Auto-approve: All policies satisfied',
    },
    {
        log_id: 'LOG-005',
        timestamp: '2026-01-05T21:00:21',
        event_type: 'auto_approved',
        employee_id: 'AC12345',
        action: 'Request auto-approved',
        details: { request_id: 'AR-DEMO001' },
        handled_by: 'AI',
        decision_reason: 'All policy checks passed',
    },
    {
        log_id: 'LOG-006',
        timestamp: '2026-01-05T21:00:22',
        event_type: 'hris_updated',
        employee_id: 'AC12345',
        action: 'HRIS record created',
        details: { request_id: 'AR-DEMO001', hris_record_id: 'HRIS-ABC123' },
        handled_by: 'AI',
    },
    {
        log_id: 'LOG-007',
        timestamp: '2026-01-05T20:30:00',
        event_type: 'escalated',
        employee_id: 'AC12346',
        action: 'Request escalated to advisor',
        details: { request_id: 'AR-DEMO002', reason: 'Short notice for critical position' },
        handled_by: 'AI',
        decision_reason: 'Short notice for critical position (Pilot)',
    },
    {
        log_id: 'LOG-008',
        timestamp: '2026-01-05T20:45:00',
        event_type: 'advisor_action',
        employee_id: 'AC12346',
        action: 'Advisor approved',
        details: { request_id: 'AR-DEMO002', advisor_id: 'ADV001', notes: 'Coverage arranged' },
        handled_by: 'HUMAN',
        decision_reason: 'Human advisor approved: Coverage arranged',
    },
];

export default function AuditLogs({ language }: AuditLogsProps) {
    const [logs, setLogs] = useState<AuditLog[]>([]);
    const [isLoading, setIsLoading] = useState(true);
    const [filters, setFilters] = useState({
        employeeId: '',
        eventType: '',
        dateFrom: '',
    });
    const [page, setPage] = useState(1);
    const pageSize = 10;

    useEffect(() => {
        loadLogs();
    }, []);

    const loadLogs = async () => {
        setIsLoading(true);
        try {
            const data = await apiService.getAuditLogs({ page, page_size: pageSize });
            setLogs(data.logs.length > 0 ? data.logs : mockLogs);
        } catch (error) {
            console.error('Failed to load logs:', error);
            setLogs(mockLogs);
        } finally {
            setIsLoading(false);
        }
    };

    const handleExport = async () => {
        // In production, this would download the logs
        alert(language === 'FR' ? 'Export des logs...' : 'Exporting logs...');
    };

    const formatTimestamp = (timestamp: string) => {
        const date = new Date(timestamp);
        return {
            date: date.toLocaleDateString(language === 'FR' ? 'fr-CA' : 'en-CA', {
                month: 'short',
                day: 'numeric',
            }),
            time: date.toLocaleTimeString(language === 'FR' ? 'fr-CA' : 'en-CA', {
                hour: '2-digit',
                minute: '2-digit',
                second: '2-digit',
            }),
        };
    };

    const getEventLabel = (eventType: string) => {
        const labels: Record<string, { en: string; fr: string }> = {
            chat_started: { en: 'Chat Started', fr: 'Discussion démarrée' },
            chat_message: { en: 'Message', fr: 'Message' },
            intent_detected: { en: 'Intent Detected', fr: 'Intention détectée' },
            policy_validated: { en: 'Policy Validated', fr: 'Politique validée' },
            auto_approved: { en: 'Auto Approved', fr: 'Auto-approuvé' },
            escalated: { en: 'Escalated', fr: 'Escaladé' },
            advisor_action: { en: 'Advisor Action', fr: 'Action conseiller' },
            hris_updated: { en: 'HRIS Updated', fr: 'HRIS mis à jour' },
        };
        return labels[eventType]?.[language.toLowerCase() as 'en' | 'fr'] || eventType;
    };

    const filteredLogs = logs.filter((log) => {
        if (filters.employeeId && !log.employee_id.toLowerCase().includes(filters.employeeId.toLowerCase())) {
            return false;
        }
        if (filters.eventType && log.event_type !== filters.eventType) {
            return false;
        }
        return true;
    });

    const stats = {
        total: logs.length,
        byAI: logs.filter((l) => l.handled_by === 'AI').length,
        byHuman: logs.filter((l) => l.handled_by === 'HUMAN').length,
        autoApproved: logs.filter((l) => l.event_type === 'auto_approved').length,
    };

    const labels = {
        title: { en: 'Audit Logs', fr: 'Journaux d\'audit' },
        subtitle: { en: 'Complete audit trail for compliance and transparency', fr: 'Piste d\'audit complète pour la conformité et la transparence' },
        export: { en: 'Export', fr: 'Exporter' },
        employeeId: { en: 'Employee ID', fr: 'ID Employé' },
        eventType: { en: 'Event Type', fr: 'Type d\'événement' },
        all: { en: 'All', fr: 'Tous' },
        timestamp: { en: 'Timestamp', fr: 'Horodatage' },
        event: { en: 'Event', fr: 'Événement' },
        action: { en: 'Action', fr: 'Action' },
        handledBy: { en: 'Handled By', fr: 'Géré par' },
        details: { en: 'Details', fr: 'Détails' },
        totalEvents: { en: 'Total Events', fr: 'Événements totaux' },
        aiHandled: { en: 'AI Handled', fr: 'Géré par IA' },
        humanHandled: { en: 'Human Handled', fr: 'Géré par humain' },
        autoApproved: { en: 'Auto Approved', fr: 'Auto-approuvé' },
        noLogs: { en: 'No logs found', fr: 'Aucun journal trouvé' },
        noLogsDesc: { en: 'Try adjusting your filters', fr: 'Essayez d\'ajuster vos filtres' },
    };

    const l = (key: keyof typeof labels) => labels[key][language.toLowerCase() as 'en' | 'fr'];

    return (
        <div className={styles.auditContainer}>
            <div className={styles.auditHeader}>
                <div className={styles.auditTitle}>
                    <h2>{l('title')}</h2>
                    <p>{l('subtitle')}</p>
                </div>
                <div className={styles.auditActions}>
                    <button className="btn btn-outline" onClick={handleExport}>
                        📥 {l('export')}
                    </button>
                </div>
            </div>

            <div className={styles.auditCard}>
                {/* Stats */}
                <div className={styles.statsRow}>
                    <div className={styles.statCard}>
                        <div className={styles.statValue}>{stats.total}</div>
                        <div className={styles.statLabel}>{l('totalEvents')}</div>
                    </div>
                    <div className={styles.statCard}>
                        <div className={styles.statValue}>{stats.byAI}</div>
                        <div className={styles.statLabel}>{l('aiHandled')}</div>
                    </div>
                    <div className={styles.statCard}>
                        <div className={styles.statValue}>{stats.byHuman}</div>
                        <div className={styles.statLabel}>{l('humanHandled')}</div>
                    </div>
                    <div className={styles.statCard}>
                        <div className={styles.statValue}>{stats.autoApproved}</div>
                        <div className={styles.statLabel}>{l('autoApproved')}</div>
                    </div>
                </div>

                {/* Filters */}
                <div className={styles.auditFilters}>
                    <div className={styles.filterGroup}>
                        <label className={styles.filterLabel}>{l('employeeId')}</label>
                        <input
                            type="text"
                            className={styles.filterInput}
                            placeholder="e.g., AC12345"
                            value={filters.employeeId}
                            onChange={(e) => setFilters({ ...filters, employeeId: e.target.value })}
                        />
                    </div>
                    <div className={styles.filterGroup}>
                        <label className={styles.filterLabel}>{l('eventType')}</label>
                        <select
                            className={styles.filterInput}
                            value={filters.eventType}
                            onChange={(e) => setFilters({ ...filters, eventType: e.target.value })}
                        >
                            <option value="">{l('all')}</option>
                            <option value="chat_started">Chat Started</option>
                            <option value="chat_message">Message</option>
                            <option value="intent_detected">Intent Detected</option>
                            <option value="policy_validated">Policy Validated</option>
                            <option value="auto_approved">Auto Approved</option>
                            <option value="escalated">Escalated</option>
                            <option value="advisor_action">Advisor Action</option>
                            <option value="hris_updated">HRIS Updated</option>
                        </select>
                    </div>
                </div>

                {/* Table */}
                {isLoading ? (
                    <div className={styles.emptyState}>
                        <p>{language === 'FR' ? 'Chargement...' : 'Loading...'}</p>
                    </div>
                ) : filteredLogs.length === 0 ? (
                    <div className={styles.emptyState}>
                        <div className="icon">📋</div>
                        <h3>{l('noLogs')}</h3>
                        <p>{l('noLogsDesc')}</p>
                    </div>
                ) : (
                    <table className={styles.logsTable}>
                        <thead>
                            <tr>
                                <th>{l('timestamp')}</th>
                                <th>{l('event')}</th>
                                <th>{l('employeeId')}</th>
                                <th>{l('action')}</th>
                                <th>{l('handledBy')}</th>
                                <th>{l('details')}</th>
                            </tr>
                        </thead>
                        <tbody>
                            {filteredLogs.map((log) => {
                                const ts = formatTimestamp(log.timestamp);
                                return (
                                    <tr key={log.log_id}>
                                        <td>
                                            <span className={styles.timestamp}>
                                                <span className={styles.timestampDate}>{ts.date}</span>
                                                {ts.time}
                                            </span>
                                        </td>
                                        <td>
                                            <span className={`${styles.eventBadge} ${styles[log.event_type]}`}>
                                                {getEventLabel(log.event_type)}
                                            </span>
                                        </td>
                                        <td>{log.employee_id}</td>
                                        <td>{log.action}</td>
                                        <td>
                                            <span className={`${styles.handledBy} ${styles[log.handled_by.toLowerCase()]}`}>
                                                {log.handled_by === 'AI' ? '🤖 AI' : '👤 Human'}
                                            </span>
                                        </td>
                                        <td className={styles.detailsCell}>
                                            {log.decision_reason ? (
                                                <span className={styles.decisionReason}>{log.decision_reason}</span>
                                            ) : (
                                                <span className={styles.detailsPreview}>
                                                    {JSON.stringify(log.details).substring(0, 50)}...
                                                </span>
                                            )}
                                        </td>
                                    </tr>
                                );
                            })}
                        </tbody>
                    </table>
                )}

                {/* Pagination */}
                <div className={styles.pagination}>
                    <span className={styles.paginationInfo}>
                        {language === 'FR'
                            ? `Affichage de ${filteredLogs.length} entrées`
                            : `Showing ${filteredLogs.length} entries`}
                    </span>
                    <div className={styles.paginationButtons}>
                        <button className={styles.pageBtn} disabled={page === 1} onClick={() => setPage(p => p - 1)}>
                            ←
                        </button>
                        <button className={`${styles.pageBtn} ${styles.active}`}>{page}</button>
                        <button className={styles.pageBtn} onClick={() => setPage(p => p + 1)}>
                            →
                        </button>
                    </div>
                </div>
            </div>
        </div>
    );
}
