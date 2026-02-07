import { useState, useRef, useEffect } from 'react'
import axios from 'axios'
import { motion, AnimatePresence } from 'framer-motion'
import './index.css'

function App() {
  const [messages, setMessages] = useState([
    { role: 'ai', text: 'Hello! I am your DSA Instructor. Ask me about Data Structures and Algorithms. Don\'t ask me stupid questions.' }
  ])
  const [input, setInput] = useState('')
  const [loading, setLoading] = useState(false)
  const messagesEndRef = useRef(null)

  const scrollToBottom = () => {
    messagesEndRef.current?.scrollIntoView({ behavior: "smooth" })
  }

  useEffect(() => {
    scrollToBottom()
  }, [messages, loading])

  const sendMessage = async () => {
    if (!input.trim() || loading) return

    const userMsg = { role: 'user', text: input }
    setMessages(prev => [...prev, userMsg])
    setInput('')
    setLoading(true)

    try {
      // Connect to the backend
      const response = await axios.post('http://localhost:8000/chat', { message: userMsg.text }, {
        headers: {
            'Content-Type': 'application/json'
        }
      })
      
      const aiMsg = { role: 'ai', text: response.data.reply }
      setMessages(prev => [...prev, aiMsg])
    } catch (error) {
      console.error("Error sending message:", error)
      setMessages(prev => [...prev, { role: 'ai', text: "Error: Could not connect to the instructor. Is the backend running at port 8000?" }])
    } finally {
      setLoading(false)
    }
  }

  const handleKeyPress = (e) => {
    if (e.key === 'Enter') sendMessage()
  }

  return (
    <div className="app-container">
      <motion.h1
        initial={{ y: -50, opacity: 0 }}
        animate={{ y: 0, opacity: 1 }}
        transition={{ duration: 0.8, type: "spring" }}
      >
        DSA Instructor AI
      </motion.h1>
      
      <motion.div 
        className="chat-container"
        initial={{ scale: 0.9, opacity: 0 }}
        animate={{ scale: 1, opacity: 1 }}
        transition={{ duration: 0.5 }}
      >
        <div className="messages-area">
          <AnimatePresence>
            {messages.map((msg, index) => (
              <motion.div
                key={index}
                initial={{ opacity: 0, x: msg.role === 'user' ? 20 : -20, scale: 0.9 }}
                animate={{ opacity: 1, x: 0, scale: 1 }}
                exit={{ opacity: 0, scale: 0.5 }}
                transition={{ duration: 0.3 }}
                className={`message ${msg.role}`}
              >
                {msg.text}
              </motion.div>
            ))}
            {loading && (
              <motion.div
                initial={{ opacity: 0 }}
                animate={{ opacity: 1 }}
                exit={{ opacity: 0 }}
                className="message ai typing"
              >
                Thinking...
              </motion.div>
            )}
          </AnimatePresence>
          <div ref={messagesEndRef} />
        </div>
        
        <div className="input-area">
          <input
            type="text"
            value={input}
            onChange={(e) => setInput(e.target.value)}
            onKeyPress={handleKeyPress}
            placeholder="Ask about arrays, linked lists, trees..."
            disabled={loading}
          />
          <motion.button
            whileHover={{ scale: 1.05, backgroundColor: "#535bf2" }}
            whileTap={{ scale: 0.95 }}
            onClick={sendMessage}
            disabled={loading}
          >
            Send
          </motion.button>
        </div>
      </motion.div>
    </div>
  )
}

export default App
