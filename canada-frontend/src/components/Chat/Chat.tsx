'use client';

import React, { useState, useRef, useEffect, useCallback } from 'react';
import styles from './Chat.module.css';
import { apiService } from '@/lib/api';

interface Message {
    id: string;
    role: 'user' | 'assistant';
    content: string;
    timestamp: Date;
    confirmationData?: Record<string, any>;
    escalated?: boolean;
}

interface ChatProps {
    language: 'EN' | 'FR';
    onWorkflowUpdate?: (sessionId: string) => void;
}

// Icons
const BotIcon = () => (
    <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="1.5" strokeLinecap="round" strokeLinejoin="round">
        <rect x="3" y="11" width="18" height="10" rx="2" />
        <circle cx="12" cy="5" r="2" />
        <path d="M12 7v4" />
        <line x1="8" y1="15" x2="8" y2="15" />
        <line x1="16" y1="15" x2="16" y2="15" />
    </svg>
);

const SendIcon = () => (
    <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round">
        <line x1="22" y1="2" x2="11" y2="13" />
        <polygon points="22 2 15 22 11 13 2 9 22 2" />
    </svg>
);

const MicrophoneIcon = () => (
    <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round">
        <path d="M12 1a3 3 0 0 0-3 3v8a3 3 0 0 0 6 0V4a3 3 0 0 0-3-3z" />
        <path d="M19 10v2a7 7 0 0 1-14 0v-2" />
        <line x1="12" y1="19" x2="12" y2="23" />
        <line x1="8" y1="23" x2="16" y2="23" />
    </svg>
);

const MicrophoneOffIcon = () => (
    <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round">
        <line x1="1" y1="1" x2="23" y2="23" />
        <path d="M9 9v3a3 3 0 0 0 5.12 2.12M15 9.34V4a3 3 0 0 0-5.94-.6" />
        <path d="M17 16.95A7 7 0 0 1 5 12v-2m14 0v2a7 7 0 0 1-.11 1.23" />
        <line x1="12" y1="19" x2="12" y2="23" />
        <line x1="8" y1="23" x2="16" y2="23" />
    </svg>
);

const VolumeIcon = () => (
    <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round">
        <polygon points="11 5 6 9 2 9 2 15 6 15 11 19 11 5" />
        <path d="M15.54 8.46a5 5 0 0 1 0 7.07" />
        <path d="M19.07 4.93a10 10 0 0 1 0 14.14" />
    </svg>
);

const VolumeOffIcon = () => (
    <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round">
        <polygon points="11 5 6 9 2 9 2 15 6 15 11 19 11 5" />
        <line x1="23" y1="9" x2="17" y2="15" />
        <line x1="17" y1="9" x2="23" y2="15" />
    </svg>
);

const StopIcon = () => (
    <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round">
        <rect x="4" y="4" width="16" height="16" rx="2" />
    </svg>
);

export default function Chat({ language, onWorkflowUpdate }: ChatProps) {
    const [sessionId, setSessionId] = useState<string | null>(null);
    const [employeeId, setEmployeeId] = useState('AC12345');
    const [messages, setMessages] = useState<Message[]>([]);
    const [inputValue, setInputValue] = useState('');
    const [isLoading, setIsLoading] = useState(false);
    const [isTyping, setIsTyping] = useState(false);
    
    // Voice mode states
    const [voiceModeEnabled, setVoiceModeEnabled] = useState(false);
    const [isRecording, setIsRecording] = useState(false);
    const [isTranscribing, setIsTranscribing] = useState(false);
    const [isSpeaking, setIsSpeaking] = useState(false);
    const [voiceError, setVoiceError] = useState<string | null>(null);
    const [whisperSTTAvailable, setWhisperSTTAvailable] = useState(false);
    
    const messagesEndRef = useRef<HTMLDivElement>(null);
    const mediaRecorderRef = useRef<MediaRecorder | null>(null);
    const audioChunksRef = useRef<Blob[]>([]);
    const synthesisRef = useRef<SpeechSynthesis | null>(null);

    // Check Whisper voice status on mount
    useEffect(() => {
        const checkVoiceStatus = async () => {
            try {
                const status = await apiService.getVoiceStatus();
                setWhisperSTTAvailable(status.stt_enabled);
                console.log('🎤 Whisper STT available:', status.stt_enabled);
            } catch (err) {
                console.log('Voice status check failed, using browser fallback');
                setWhisperSTTAvailable(false);
            }
        };
        
        checkVoiceStatus();
        
        // Initialize browser TTS
        if (typeof window !== 'undefined' && window.speechSynthesis) {
            synthesisRef.current = window.speechSynthesis;
        }
    }, []);

    const scrollToBottom = () => {
        messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' });
    };

    useEffect(() => {
        scrollToBottom();
    }, [messages, isTyping]);

    // Text-to-Speech function (uses browser API)
    const speak = useCallback((text: string) => {
        if (!synthesisRef.current || !voiceModeEnabled) return;

        synthesisRef.current.cancel();

        const utterance = new SpeechSynthesisUtterance(text);
        utterance.lang = language === 'FR' ? 'fr-CA' : 'en-CA';
        utterance.rate = 1.0;
        utterance.pitch = 1.0;
        utterance.volume = 1.0;

        utterance.onstart = () => setIsSpeaking(true);
        utterance.onend = () => setIsSpeaking(false);
        utterance.onerror = () => setIsSpeaking(false);

        synthesisRef.current.speak(utterance);
    }, [language, voiceModeEnabled]);

    const stopSpeaking = useCallback(() => {
        if (synthesisRef.current) {
            synthesisRef.current.cancel();
            setIsSpeaking(false);
        }
    }, []);

    // Start audio recording for Whisper STT
    const startRecording = useCallback(async () => {
        try {
            setVoiceError(null);
            audioChunksRef.current = [];
            
            const stream = await navigator.mediaDevices.getUserMedia({ 
                audio: {
                    echoCancellation: true,
                    noiseSuppression: true,
                    sampleRate: 16000
                } 
            });
            
            const mediaRecorder = new MediaRecorder(stream, {
                mimeType: 'audio/webm;codecs=opus'
            });
            
            mediaRecorder.ondataavailable = (event) => {
                if (event.data.size > 0) {
                    audioChunksRef.current.push(event.data);
                }
            };
            
            mediaRecorder.onstop = async () => {
                // Stop all tracks
                stream.getTracks().forEach(track => track.stop());
                
                if (audioChunksRef.current.length === 0) {
                    setVoiceError(language === 'FR' ? 'Aucun audio enregistré' : 'No audio recorded');
                    return;
                }
                
                const audioBlob = new Blob(audioChunksRef.current, { type: 'audio/webm' });
                
                // Transcribe using Whisper
                await transcribeWithWhisper(audioBlob);
            };
            
            mediaRecorderRef.current = mediaRecorder;
            mediaRecorder.start(100); // Collect data every 100ms
            setIsRecording(true);
            
            console.log('🎤 Recording started with Whisper STT');
            
        } catch (err: any) {
            console.error('Failed to start recording:', err);
            if (err.name === 'NotAllowedError') {
                setVoiceError(language === 'FR' ? 'Accès au microphone refusé' : 'Microphone access denied');
            } else {
                setVoiceError(language === 'FR' ? 'Échec du démarrage' : 'Failed to start recording');
            }
        }
    }, [language]);

    const stopRecording = useCallback(() => {
        if (mediaRecorderRef.current && isRecording) {
            mediaRecorderRef.current.stop();
            setIsRecording(false);
            setIsTranscribing(true);
            console.log('🎤 Recording stopped, transcribing...');
        }
    }, [isRecording]);

    // Transcribe audio using Whisper API
    const transcribeWithWhisper = async (audioBlob: Blob) => {
        try {
            console.log('🤖 Sending audio to Whisper for transcription...');
            
            const result = await apiService.transcribeAudio(audioBlob, language);
            
            setIsTranscribing(false);
            
            if (result.success && result.transcript) {
                console.log('✅ Whisper transcription:', result.transcript);
                setInputValue(result.transcript);
                
                // Auto-send after transcription
                if (sessionId && result.transcript.trim()) {
                    setTimeout(() => {
                        handleVoiceSend(result.transcript);
                    }, 300);
                }
            } else {
                setVoiceError(result.error || (language === 'FR' ? 'Transcription échouée' : 'Transcription failed'));
            }
        } catch (err: any) {
            console.error('Whisper transcription error:', err);
            setIsTranscribing(false);
            setVoiceError(language === 'FR' ? 'Erreur de transcription' : 'Transcription error');
        }
    };

    const handleVoiceSend = async (transcript: string) => {
        if (!transcript.trim() || !sessionId) return;

        const userMessage: Message = {
            id: Date.now().toString(),
            role: 'user',
            content: transcript.trim(),
            timestamp: new Date(),
        };

        setMessages((prev) => [...prev, userMessage]);
        setInputValue('');
        setIsTyping(true);

        try {
            const response = await apiService.sendMessage({
                session_id: sessionId,
                message: userMessage.content,
                language,
            });

            await new Promise((resolve) => setTimeout(resolve, 500));

            const assistantMessage: Message = {
                id: (Date.now() + 1).toString(),
                role: 'assistant',
                content: response.response,
                timestamp: new Date(),
                confirmationData: response.confirmation_data,
                escalated: response.escalated,
            };

            setMessages((prev) => [...prev, assistantMessage]);

            // Auto-speak response in voice mode
            if (voiceModeEnabled) {
                speak(response.response);
            }

            if (onWorkflowUpdate) {
                onWorkflowUpdate(sessionId);
            }
        } catch (error) {
            console.error('Failed to send message:', error);
            const mockResponse = getMockResponse(userMessage.content, language);
            setMessages((prev) => [...prev, mockResponse]);

            if (voiceModeEnabled) {
                speak(mockResponse.content);
            }
        } finally {
            setIsTyping(false);
        }
    };

    const startSession = async () => {
        setIsLoading(true);
        try {
            const response = await apiService.startChat({
                employee_id: employeeId,
                language,
            });

            setSessionId(response.session_id);
            const welcomeMessage: Message = {
                id: '1',
                role: 'assistant',
                content: response.welcome_message,
                timestamp: new Date(),
            };
            setMessages([welcomeMessage]);

            if (voiceModeEnabled) {
                speak(response.welcome_message);
            }
        } catch (error) {
            console.error('Failed to start session:', error);
            const mockSessionId = `SES-DEMO${Date.now()}`;
            setSessionId(mockSessionId);
            const welcomeContent = language === 'FR'
                ? "Bonjour! Je suis l'assistant RH d'Air Canada. Je peux vous aider à signaler une absence ou à répondre à vos questions RH. Comment puis-je vous aider aujourd'hui?"
                : "Hello! I'm Air Canada's HR Assistant. I can help you report an absence or answer your HR questions. How may I help you today?";
            setMessages([
                {
                    id: '1',
                    role: 'assistant',
                    content: welcomeContent,
                    timestamp: new Date(),
                },
            ]);

            if (voiceModeEnabled) {
                speak(welcomeContent);
            }
        } finally {
            setIsLoading(false);
        }
    };

    const sendMessage = async () => {
        if (!inputValue.trim() || !sessionId) return;

        const userMessage: Message = {
            id: Date.now().toString(),
            role: 'user',
            content: inputValue.trim(),
            timestamp: new Date(),
        };

        setMessages((prev) => [...prev, userMessage]);
        setInputValue('');
        setIsTyping(true);

        try {
            const response = await apiService.sendMessage({
                session_id: sessionId,
                message: userMessage.content,
                language,
            });

            await new Promise((resolve) => setTimeout(resolve, 500));

            const assistantMessage: Message = {
                id: (Date.now() + 1).toString(),
                role: 'assistant',
                content: response.response,
                timestamp: new Date(),
                confirmationData: response.confirmation_data,
                escalated: response.escalated,
            };

            setMessages((prev) => [...prev, assistantMessage]);

            if (voiceModeEnabled) {
                speak(response.response);
            }

            if (onWorkflowUpdate) {
                onWorkflowUpdate(sessionId);
            }
        } catch (error) {
            console.error('Failed to send message:', error);
            const mockResponse = getMockResponse(userMessage.content, language);
            setMessages((prev) => [...prev, mockResponse]);

            if (voiceModeEnabled) {
                speak(mockResponse.content);
            }
        } finally {
            setIsTyping(false);
        }
    };

    const getMockResponse = (userInput: string, lang: 'EN' | 'FR'): Message => {
        const input = userInput.toLowerCase();

        if (input.includes('sick') || input.includes('ill') || input.includes('malade') || input.includes("can't come")) {
            return {
                id: Date.now().toString(),
                role: 'assistant',
                content: lang === 'FR'
                    ? "Je comprends que vous ne pouvez pas travailler aujourd'hui. Je vais traiter votre demande de congé maladie.\n\nPermetez-moi de confirmer:\n• Date: 6 janvier 2026\n• Type: Congé maladie\n• Employé: AC12345\n\nEst-ce correct?"
                    : "I understand you're unable to work today. I'll process your sick leave request.\n\nLet me confirm the details:\n• Date: January 6, 2026\n• Type: Sick Leave\n• Employee: AC12345\n\nIs this correct?",
                timestamp: new Date(),
                confirmationData: {
                    date: '2026-01-06',
                    reason: 'sick',
                },
            };
        }

        if (input.includes('yes') || input.includes('confirm') || input.includes('oui') || input.includes('correct')) {
            return {
                id: Date.now().toString(),
                role: 'assistant',
                content: lang === 'FR'
                    ? "Votre demande de congé maladie a été approuvée et enregistrée dans le système.\n\nDétails:\n• ID de demande: AR-" + Math.random().toString(36).substring(7).toUpperCase() + "\n• Statut: Approuvé\n• Traité par: Assistant IA\n\nVotre gestionnaire a été notifié automatiquement. Prenez soin de vous et bon rétablissement!"
                    : "Your sick leave request has been approved and recorded in the system.\n\nDetails:\n• Request ID: AR-" + Math.random().toString(36).substring(7).toUpperCase() + "\n• Status: Approved\n• Processed by: AI Assistant\n\nYour manager has been automatically notified. Take care and get well soon!",
                timestamp: new Date(),
            };
        }

        return {
            id: Date.now().toString(),
            role: 'assistant',
            content: lang === 'FR'
                ? "Je peux vous aider avec les demandes d'absence, les questions sur les congés et le support RH général. Voulez-vous signaler une absence pour aujourd'hui?"
                : "I can help you with absence requests, leave inquiries, and general HR support. Would you like to report an absence for today?",
            timestamp: new Date(),
        };
    };

    const handleKeyPress = (e: React.KeyboardEvent) => {
        if (e.key === 'Enter' && !e.shiftKey) {
            e.preventDefault();
            sendMessage();
        }
    };

    const toggleVoiceMode = () => {
        if (voiceModeEnabled) {
            if (isRecording) stopRecording();
            stopSpeaking();
        }
        setVoiceModeEnabled(!voiceModeEnabled);
        setVoiceError(null);
    };

    const handleMicClick = () => {
        if (isRecording) {
            stopRecording();
        } else {
            startRecording();
        }
    };

    const quickActions = language === 'FR'
        ? ['Signaler une absence', "Je suis malade aujourd'hui", 'Vérifier mes congés']
        : ['Report an absence', "I'm sick today", 'Check my leave balance'];

    if (!sessionId) {
        return (
            <div className={styles.chatContainer}>
                <div className={styles.sessionSetup}>
                    <div className={styles.sessionIcon}>
                        <BotIcon />
                    </div>
                    <h2>{language === 'FR' ? 'Assistant RH Air Canada' : 'Air Canada HR Assistant'}</h2>
                    <p>
                        {language === 'FR'
                            ? "Bienvenue! Entrez votre identifiant employé pour commencer. Je peux vous aider à signaler des absences et répondre à vos questions RH."
                            : "Welcome! Enter your employee ID to get started. I can help you report absences and answer your HR questions."}
                    </p>
                    <div className={styles.sessionForm}>
                        <div className={styles.formGroup}>
                            <label className={styles.formLabel}>
                                {language === 'FR' ? "Identifiant Employé" : "Employee ID"}
                            </label>
                            <input
                                type="text"
                                value={employeeId}
                                onChange={(e) => setEmployeeId(e.target.value)}
                                placeholder="e.g., AC12345"
                            />
                        </div>
                        
                        {/* Voice Mode Toggle on Session Setup */}
                        <div className={styles.formGroup}>
                            <label className={styles.formLabel}>
                                {language === 'FR' ? "Mode Vocal (Whisper AI)" : "Voice Mode (Whisper AI)"}
                            </label>
                            <button
                                type="button"
                                className={`${styles.voiceToggle} ${voiceModeEnabled ? styles.voiceActive : ''}`}
                                onClick={toggleVoiceMode}
                                style={{ width: '100%', justifyContent: 'center', gap: '8px' }}
                            >
                                {voiceModeEnabled ? <VolumeIcon /> : <VolumeOffIcon />}
                                <span style={{ fontSize: '14px', fontWeight: 500 }}>
                                    {voiceModeEnabled 
                                        ? (language === 'FR' ? 'Activé' : 'Enabled')
                                        : (language === 'FR' ? 'Désactivé' : 'Disabled')}
                                </span>
                            </button>
                            {whisperSTTAvailable && (
                                <small style={{ display: 'block', marginTop: '4px', color: '#22c55e', fontSize: '12px' }}>
                                    ✓ {language === 'FR' ? 'Propulsé par Whisper' : 'Powered by Whisper'}
                                </small>
                            )}
                        </div>
                        
                        <button
                            className="btn btn-primary btn-lg"
                            onClick={startSession}
                            disabled={isLoading || !employeeId}
                        >
                            {isLoading
                                ? (language === 'FR' ? 'Connexion...' : 'Connecting...')
                                : (language === 'FR' ? 'Démarrer la discussion' : 'Start Chat')}
                        </button>
                    </div>
                </div>
            </div>
        );
    }

    return (
        <div className={styles.chatContainer}>
            <div className={styles.chatHeader}>
                <div className={styles.chatHeaderInfo}>
                    <div className={styles.chatAvatar}>
                        <BotIcon />
                    </div>
                    <div className={styles.chatHeaderText}>
                        <h3>{language === 'FR' ? 'Assistant RH' : 'HR Assistant'}</h3>
                        <p>
                            Air Canada • {language === 'FR' ? 'Disponible 24/7' : 'Available 24/7'}
                            {voiceModeEnabled && (
                                <span style={{ marginLeft: '8px', color: '#4ADE80' }}>
                                    🎤 {language === 'FR' ? 'Whisper Voice' : 'Whisper Voice'}
                                </span>
                            )}
                        </p>
                    </div>
                </div>
                <div className={styles.chatStatus}>
                    <span className={styles.statusDot}></span>
                    {language === 'FR' ? 'En ligne' : 'Online'}
                </div>
            </div>

            <div className={styles.chatMessages}>
                {messages.map((message) => (
                    <div
                        key={message.id}
                        className={`${styles.messageWrapper} ${styles[message.role]}`}
                    >
                        <div className={`${styles.message} ${styles[message.role]}`}>
                            {message.content}
                            <span className={styles.messageTime}>
                                {message.timestamp.toLocaleTimeString(language === 'FR' ? 'fr-CA' : 'en-CA', {
                                    hour: '2-digit',
                                    minute: '2-digit',
                                })}
                            </span>
                        </div>
                    </div>
                ))}

                {messages.some(m => m.escalated) && (
                    <div className={styles.escalationNotice}>
                        <h4>
                            {language === 'FR' ? 'Demande Escaladée' : 'Request Escalated'}
                        </h4>
                        <p>
                            {language === 'FR'
                                ? 'Votre demande a été transmise à un conseiller RH pour examen.'
                                : 'Your request has been forwarded to an HR advisor for review.'}
                        </p>
                    </div>
                )}

                {isTyping && (
                    <div className={styles.messageWrapper}>
                        <div className={styles.typingIndicator}>
                            <div className={styles.typingDots}>
                                <span className={styles.typingDot}></span>
                                <span className={styles.typingDot}></span>
                                <span className={styles.typingDot}></span>
                            </div>
                        </div>
                    </div>
                )}
                <div ref={messagesEndRef} />
            </div>

            <div className={styles.chatInputArea}>
                {/* Voice Mode Status Indicator */}
                {(isRecording || isTranscribing || isSpeaking) && (
                    <div className={styles.voiceIndicator}>
                        {isRecording && (
                            <div className={styles.listeningPulse}>
                                <MicrophoneIcon />
                                <span>{language === 'FR' ? 'Enregistrement...' : 'Recording...'}</span>
                            </div>
                        )}
                        {isTranscribing && (
                            <div className={styles.listeningPulse}>
                                <span>🤖</span>
                                <span>{language === 'FR' ? 'Whisper transcrit...' : 'Whisper transcribing...'}</span>
                            </div>
                        )}
                        {isSpeaking && (
                            <div className={styles.speakingIndicator}>
                                <VolumeIcon />
                                <span>{language === 'FR' ? 'Parle...' : 'Speaking...'}</span>
                            </div>
                        )}
                    </div>
                )}

                {/* Voice Mode Error */}
                {voiceError && voiceModeEnabled && (
                    <div className={styles.voiceError}>
                        <span>⚠️ {voiceError}</span>
                    </div>
                )}

                <div className={styles.chatInputWrapper}>
                    {/* Voice Mode Toggle */}
                    <button
                        className={`${styles.voiceToggle} ${voiceModeEnabled ? styles.voiceActive : ''}`}
                        onClick={toggleVoiceMode}
                        title={language === 'FR' ? 'Mode vocal Whisper' : 'Whisper voice mode'}
                    >
                        {voiceModeEnabled ? <VolumeIcon /> : <VolumeOffIcon />}
                    </button>

                    <textarea
                        className={styles.chatInput}
                        value={inputValue}
                        onChange={(e) => setInputValue(e.target.value)}
                        onKeyPress={handleKeyPress}
                        placeholder={
                            isRecording
                                ? (language === 'FR' ? 'Enregistrement en cours...' : 'Recording...')
                                : isTranscribing
                                    ? (language === 'FR' ? 'Transcription Whisper...' : 'Whisper transcribing...')
                                    : voiceModeEnabled
                                        ? (language === 'FR' ? 'Cliquez 🎤 ou tapez...' : 'Click 🎤 or type...')
                                        : (language === 'FR' ? 'Tapez votre message...' : 'Type your message...')
                        }
                        rows={1}
                        disabled={isRecording || isTranscribing}
                    />

                    {/* Microphone Button (when voice mode enabled) */}
                    {voiceModeEnabled && (
                        <button
                            className={`${styles.micButton} ${isRecording ? styles.listening : ''}`}
                            onClick={handleMicClick}
                            disabled={isTyping || isSpeaking || isTranscribing}
                            title={
                                isRecording
                                    ? (language === 'FR' ? 'Arrêter' : 'Stop')
                                    : (language === 'FR' ? 'Enregistrer' : 'Record')
                            }
                        >
                            {isRecording ? <StopIcon /> : <MicrophoneIcon />}
                        </button>
                    )}

                    <button
                        className={styles.sendButton}
                        onClick={sendMessage}
                        disabled={!inputValue.trim() || isTyping || isRecording || isTranscribing}
                    >
                        <SendIcon />
                    </button>
                </div>

                {messages.length === 1 && (
                    <div className={styles.quickActions}>
                        {quickActions.map((action, index) => (
                            <button
                                key={index}
                                className={styles.quickAction}
                                onClick={() => setInputValue(action)}
                            >
                                {action}
                            </button>
                        ))}
                    </div>
                )}
            </div>
        </div>
    );
}
