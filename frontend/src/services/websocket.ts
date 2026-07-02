type MessageCallback = (data: any) => void;

class WebSocketService {
  private socket: WebSocket | null = null;
  private listeners: Set<MessageCallback> = new Set();
  private reconnectInterval = 3000;
  private maxReconnectAttempts = 10;
  private reconnectAttempts = 0;
  private isConnecting = false;

  public connect() {
    if (this.socket || this.isConnecting) return;
    
    this.isConnecting = true;
    const wsUrl = 'ws://localhost:8000/ws/live-scores';
    
    try {
      this.socket = new WebSocket(wsUrl);
      
      this.socket.onopen = () => {
        console.log('WebSocket Connection to ArenalAI live feed successful!');
        this.reconnectAttempts = 0;
        this.isConnecting = false;
      };
      
      this.socket.onmessage = (event) => {
        try {
          const data = JSON.parse(event.data);
          this.listeners.forEach((callback) => callback(data));
        } catch (err) {
          console.error('Error parsing WebSocket message content:', err);
        }
      };
      
      this.socket.onclose = (event) => {
        console.warn(`WebSocket closed: ${event.reason}. Retrying connection...`);
        this.socket = null;
        this.isConnecting = false;
        this.attemptReconnect();
      };
      
      this.socket.onerror = (err) => {
        console.error('WebSocket connection error:', err);
      };
    } catch (e) {
      this.isConnecting = false;
      this.attemptReconnect();
    }
  }

  private attemptReconnect() {
    if (this.reconnectAttempts >= this.maxReconnectAttempts) {
      console.error('Max WebSocket reconnection attempts reached.');
      return;
    }
    this.reconnectAttempts++;
    setTimeout(() => {
      console.log(`Reconnecting attempt ${this.reconnectAttempts}...`);
      this.connect();
    }, this.reconnectInterval);
  }

  public subscribe(callback: MessageCallback) {
    this.listeners.add(callback);
    // Auto-connect if not already connected
    if (!this.socket) {
      this.connect();
    }
    // Return unsubscribe function
    return () => {
      this.listeners.delete(callback);
    };
  }

  public send(message: any) {
    if (this.socket && this.socket.readyState === WebSocket.OPEN) {
      this.socket.send(JSON.stringify(message));
    } else {
      console.error('WebSocket is not open. Message not sent.');
    }
  }
}

export const liveScoresWS = new WebSocketService();
