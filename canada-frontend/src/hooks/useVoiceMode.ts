// Custom hook for voice functionality using Web Speech API
import { useState, useEffect, useCallback, useRef } from 'react';

interface VoiceOptions {
    language: 'EN' | 'FR';
    onTranscript: (text: string) => void;
    onSpeechEnd?: () => void;
}

export function useVoiceMode({ language, onTranscript, onSpeechEnd }: VoiceOptions) {
    const [isListening, setIsListening] = useState(false);
    const [isSpeaking, setIsSpeaking] = useState(false);
    const [isSupported, setIsSupported] = useState(false);
    const [error, setError] = useState<string | null>(null);

    const recognitionRef = useRef<any>(null);
    const synthesisRef = useRef<SpeechSynthesis | null>(null);

    useEffect(() => {
        console.log('🔧 [DEBUG] useVoiceMode effect running...');
        console.log('🔧 [DEBUG] Language:', language);

        // Check if browser supports Web Speech API
        const SpeechRecognition = (window as any).SpeechRecognition || (window as any).webkitSpeechRecognition;
        const speechSynthesis = window.speechSynthesis;

        console.log('🔧 [DEBUG] SpeechRecognition available:', !!SpeechRecognition);
        console.log('🔧 [DEBUG] speechSynthesis available:', !!speechSynthesis);

        if (SpeechRecognition && speechSynthesis) {
            console.log('✅ [DEBUG] Web Speech API is supported');
            setIsSupported(true);
            synthesisRef.current = speechSynthesis;

            // Initialize Speech Recognition
            console.log('🔧 [DEBUG] Creating SpeechRecognition instance...');
            const recognition = new SpeechRecognition();
            recognition.continuous = false;
            recognition.interimResults = false;
            recognition.lang = language === 'FR' ? 'fr-CA' : 'en-CA';
            recognition.maxAlternatives = 1;

            console.log('🔧 [DEBUG] Recognition settings:');
            console.log('  - continuous:', recognition.continuous);
            console.log('  - interimResults:', recognition.interimResults);
            console.log('  - lang:', recognition.lang);
            console.log('  - maxAlternatives:', recognition.maxAlternatives);

            recognition.onstart = () => {
                console.log('✅✅✅ [ONSTART] Speech recognition STARTED successfully');
                console.log('🎤 [ONSTART] User should now be able to speak');
                setIsListening(true);
                setError(null);
            };

            recognition.onresult = (event: any) => {
                const transcript = event.results[0][0].transcript;
                const confidence = event.results[0][0].confidence;
                console.log('✅✅✅ [ONRESULT] Voice transcript received:', transcript);
                console.log('🔧 [ONRESULT] Confidence:', confidence);
                console.log('🔧 [ONRESULT] Calling onTranscript callback...');
                onTranscript(transcript);
            };

            recognition.onerror = (event: any) => {
                console.error('❌❌❌ [ONERROR] Speech recognition error:', event.error);
                console.error('🔧 [ONERROR] Error type:', event.error);
                console.error('🔧 [ONERROR] Full error event:', event);
                console.error('🔧 [ONERROR] Error message:', event.message);

                let errorMessage = 'Voice recognition error';
                switch (event.error) {
                    case 'no-speech':
                        errorMessage = 'No speech detected. Please try again.';
                        console.error('❌ [ONERROR] Reason: No speech was detected');
                        break;
                    case 'audio-capture':
                        errorMessage = 'No microphone found. Please connect a microphone.';
                        console.error('❌ [ONERROR] Reason: No microphone could be found');
                        break;
                    case 'not-allowed':
                        errorMessage = 'Microphone access denied. Please allow microphone permissions in your browser settings.';
                        console.error('❌ [ONERROR] Reason: Microphone permission was denied');
                        break;
                    case 'aborted':
                        errorMessage = 'Speech recognition was aborted.';
                        console.error('❌ [ONERROR] Reason: Recognition was aborted');
                        break;
                    default:
                        errorMessage = `Voice recognition error: ${event.error}`;
                        console.error('❌ [ONERROR] Reason: Unknown error');
                }

                setError(errorMessage);
                setIsListening(false);
            };

            recognition.onend = () => {
                console.log('🔴🔴🔴 [ONEND] Speech recognition ended');
                console.log('🔧 [ONEND] isListening will be set to false');
                setIsListening(false);
                if (onSpeechEnd) {
                    console.log('🔧 [ONEND] Calling onSpeechEnd callback...');
                    onSpeechEnd();
                }
            };

            recognitionRef.current = recognition;
        } else {
            setIsSupported(false);
            setError('Voice mode is not supported in this browser');
        }

        return () => {
            if (recognitionRef.current) {
                recognitionRef.current.abort();
            }
            if (synthesisRef.current) {
                synthesisRef.current.cancel();
            }
        };
    }, [language, onTranscript, onSpeechEnd]);

    const startListening = useCallback(() => {
        console.log('🔵🔵🔵 [START_LISTENING] Function called');
        console.log('🔧 [START_LISTENING] Current state:');
        console.log('  - isSupported:', isSupported);
        console.log('  - isListening:', isListening);
        console.log('  - recognitionRef.current exists:', !!recognitionRef.current);

        if (!isSupported || !recognitionRef.current) {
            console.error('❌ [START_LISTENING] Cannot start - voice recognition not available');
            console.error('  - isSupported:', isSupported);
            console.error('  - recognitionRef.current:', recognitionRef.current);
            setError('Voice recognition not available');
            return;
        }

        // Don't start if already listening
        if (isListening) {
            console.warn('⚠️ [START_LISTENING] Already listening, cannot start again');
            return;
        }

        try {
            console.log('🔵 [START_LISTENING] Attempting to start recognition...');
            console.log('🔧 [START_LISTENING] Clearing any previous errors...');
            setError(null);

            console.log('🔵 [START_LISTENING] Calling recognition.start()...');
            recognitionRef.current.start();

            console.log('✅ [START_LISTENING] recognition.start() called successfully');
            console.log('🔧 [START_LISTENING] Setting isListening to true...');
            setIsListening(true);

            console.log('✅✅✅ [START_LISTENING] Speech recognition start sequence completed');
            console.log('🎤 [START_LISTENING] Waiting for ONSTART event to fire...');
        } catch (err: any) {
            console.error('❌❌❌ [START_LISTENING] EXCEPTION caught while starting recognition');
            console.error('🔧 [START_LISTENING] Exception details:');
            console.error('  - name:', err.name);
            console.error('  - message:', err.message);
            console.error('  - stack:', err.stack);

            // Handle specific error cases
            if (err.name === 'NotAllowedError') {
                console.error('❌ [START_LISTENING] NotAllowedError - Permission denied');
                setError('Microphone permission denied. Please allow microphone access.');
            } else if (err.name === 'InvalidStateError') {
                // Recognition already started, try to stop and restart
                console.warn('⚠️ [START_LISTENING] InvalidStateError - Recognition already running');
                console.log('🔧 [START_LISTENING] Attempting to stop and restart...');
                recognitionRef.current.stop();
                setTimeout(() => {
                    try {
                        console.log('🔵 [START_LISTENING] Retry: Calling recognition.start()...');
                        recognitionRef.current.start();
                        setIsListening(true);
                        console.log('✅ [START_LISTENING] Retry successful');
                    } catch (retryErr) {
                        console.error('❌ [START_LISTENING] Retry failed:', retryErr);
                        setError('Failed to start voice recognition');
                    }
                }, 100);
            } else {
                console.error('❌ [START_LISTENING] Unknown error type');
                setError('Failed to start voice recognition: ' + err.message);
            }
            setIsListening(false);
        }
    }, [isSupported, isListening]);

    const stopListening = useCallback(() => {
        if (recognitionRef.current) {
            recognitionRef.current.stop();
            setIsListening(false);
        }
    }, []);

    const speak = useCallback((text: string) => {
        if (!isSupported || !synthesisRef.current) {
            return;
        }

        // Cancel any ongoing speech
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
    }, [isSupported, language]);

    const stopSpeaking = useCallback(() => {
        if (synthesisRef.current) {
            synthesisRef.current.cancel();
            setIsSpeaking(false);
        }
    }, []);

    return {
        isListening,
        isSpeaking,
        isSupported,
        error,
        startListening,
        stopListening,
        speak,
        stopSpeaking,
    };
}
