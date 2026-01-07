/**
 * API Service - Handles all backend communication
 */

const API_BASE_URL = process.env.NEXT_PUBLIC_API_URL || 'http://localhost:8000';

export interface ChatStartRequest {
    employee_id: string;
    language: 'EN' | 'FR';
}

export interface ChatStartResponse {
    session_id: string;
    welcome_message: string;
    language: string;
}

export interface ChatMessageRequest {
    session_id: string;
    message: string;
    language?: 'EN' | 'FR';
}

export interface ChatMessageResponse {
    session_id: string;
    response: string;
    requires_confirmation: boolean;
    confirmation_data?: Record<string, any>;
    escalated: boolean;
    workflow_step?: string;
    timestamp: string;
}

export interface WorkflowStep {
    id: string;
    name: string;
    description: string;
    status: 'pending' | 'active' | 'completed' | 'skipped';
    handled_by: 'AI' | 'HUMAN';
}

export interface WorkflowVisualization {
    session_id: string;
    current_step: string;
    steps: WorkflowStep[];
    is_complete: boolean;
    outcome?: string;
}

export interface PendingRequest {
    request_id: string;
    employee_id: string;
    employee_name: string;
    request_type: string;
    date: string;
    reason: string;
    ai_recommendation: string;
    confidence_score: number;
    escalation_reason: string;
    transcript: Array<{ role: string; content: string }>;
    created_at: string;
}

export interface AuditLog {
    log_id: string;
    timestamp: string;
    event_type: string;
    employee_id: string;
    action: string;
    details: Record<string, any>;
    handled_by: string;
    decision_reason?: string;
}

class APIService {
    private baseUrl: string;

    constructor() {
        this.baseUrl = API_BASE_URL;
    }

    private async request<T>(
        endpoint: string,
        options: RequestInit = {}
    ): Promise<T> {
        const url = `${this.baseUrl}${endpoint}`;

        const defaultHeaders: HeadersInit = {
            'Content-Type': 'application/json',
        };

        const response = await fetch(url, {
            ...options,
            headers: {
                ...defaultHeaders,
                ...options.headers,
            },
        });

        if (!response.ok) {
            const error = await response.json().catch(() => ({ detail: 'An error occurred' }));
            throw new Error(error.detail || `HTTP ${response.status}`);
        }

        return response.json();
    }

    // Chat endpoints
    async startChat(data: ChatStartRequest): Promise<ChatStartResponse> {
        return this.request<ChatStartResponse>('/chat/start', {
            method: 'POST',
            body: JSON.stringify(data),
        });
    }

    async sendMessage(data: ChatMessageRequest): Promise<ChatMessageResponse> {
        return this.request<ChatMessageResponse>('/chat/message', {
            method: 'POST',
            body: JSON.stringify(data),
        });
    }

    async getWorkflow(sessionId: string): Promise<WorkflowVisualization> {
        return this.request<WorkflowVisualization>(`/chat/session/${sessionId}/workflow`);
    }

    // Advisor endpoints
    async getPendingRequests(): Promise<PendingRequest[]> {
        return this.request<PendingRequest[]>('/advisor/pending');
    }

    async getRequestDetails(requestId: string): Promise<any> {
        return this.request<any>(`/advisor/request/${requestId}`);
    }

    async approveRequest(requestId: string, advisorId: string, notes?: string): Promise<any> {
        return this.request<any>('/advisor/action', {
            method: 'POST',
            body: JSON.stringify({
                request_id: requestId,
                action: 'approve',
                advisor_id: advisorId,
                notes,
            }),
        });
    }

    async rejectRequest(requestId: string, advisorId: string, notes?: string): Promise<any> {
        return this.request<any>('/advisor/action', {
            method: 'POST',
            body: JSON.stringify({
                request_id: requestId,
                action: 'reject',
                advisor_id: advisorId,
                notes,
            }),
        });
    }

    // Audit endpoints
    async getAuditLogs(params?: {
        employee_id?: string;
        session_id?: string;
        page?: number;
        page_size?: number;
    }): Promise<{ logs: AuditLog[]; total_count: number }> {
        const queryParams = new URLSearchParams();
        if (params?.employee_id) queryParams.append('employee_id', params.employee_id);
        if (params?.session_id) queryParams.append('session_id', params.session_id);
        if (params?.page) queryParams.append('page', params.page.toString());
        if (params?.page_size) queryParams.append('page_size', params.page_size.toString());

        const query = queryParams.toString();
        return this.request<{ logs: AuditLog[]; total_count: number }>(
            `/audit/logs${query ? `?${query}` : ''}`
        );
    }

    async getSessionTranscript(sessionId: string): Promise<any> {
        return this.request<any>(`/audit/session/${sessionId}/transcript`);
    }

    async exportSessionLogs(sessionId: string, format: 'json' | 'text' = 'json'): Promise<any> {
        return this.request<any>(`/audit/export/${sessionId}?format=${format}`);
    }

    // Settings endpoints
    async getSettings(): Promise<{ has_api_key: boolean; gemini_model: string; app_version: string }> {
        return this.request<any>('/settings/');
    }

    async setApiKey(apiKey: string): Promise<any> {
        return this.request<any>('/settings/api-key', {
            method: 'POST',
            body: JSON.stringify({ google_api_key: apiKey }),
        });
    }

    async healthCheck(): Promise<any> {
        return this.request<any>('/health');
    }

    // Voice endpoints
    async transcribeAudio(audioBlob: Blob, language: 'EN' | 'FR' = 'EN'): Promise<{
        success: boolean;
        transcript: string;
        language?: string;
        error?: string;
    }> {
        const formData = new FormData();
        formData.append('audio', audioBlob, 'recording.webm');
        
        const url = `${this.baseUrl}/voice/transcribe?language=${language}`;
        
        const response = await fetch(url, {
            method: 'POST',
            body: formData,
        });

        if (!response.ok) {
            const error = await response.json().catch(() => ({ detail: 'Transcription failed' }));
            throw new Error(error.detail || `HTTP ${response.status}`);
        }

        return response.json();
    }

    async getVoiceStatus(): Promise<{
        whisper_available: boolean;
        model_loaded: boolean;
        stt_enabled: boolean;
        stt_engine: string;
        tts_method: string;
    }> {
        return this.request<any>('/voice/status');
    }
}

export const apiService = new APIService();
