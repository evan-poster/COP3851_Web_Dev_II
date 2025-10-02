import React, { useState, useEffect } from 'react'
import ItemList from './components/ItemList'
import AddItemForm from './components/AddItemForm'
import './App.css'

const API_BASE_URL = 'http://127.0.0.1:8011'

function App() {
  const [items, setItems] = useState([])
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState('')
  const [addingItem, setAddingItem] = useState(false)

  // Fetch items from API
  const fetchItems = async () => {
    setLoading(true)
    setError('')
    
    try {
      const response = await fetch(`${API_BASE_URL}/items`)
      if (!response.ok) {
        throw new Error(`HTTP error! status: ${response.status}`)
      }
      const data = await response.json()
      setItems(data)
    } catch (err) {
      setError('Failed to fetch items. Make sure the backend server is running.')
      console.error('Error fetching items:', err)
    } finally {
      setLoading(false)
    }
  }

  // Add new item
  const addItem = async (itemName) => {
    setAddingItem(true)
    
    try {
      const response = await fetch(`${API_BASE_URL}/items`, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({ name: itemName }),
      })
      
      if (!response.ok) {
        const errorData = await response.json()
        throw new Error(errorData.detail || `HTTP error! status: ${response.status}`)
      }
      
      const newItem = await response.json()
      setItems(prevItems => [...prevItems, newItem])
    } catch (err) {
      throw new Error(err.message || 'Failed to add item')
    } finally {
      setAddingItem(false)
    }
  }

  // Delete item (bonus feature)
  const deleteItem = async (itemId) => {
    try {
      const response = await fetch(`${API_BASE_URL}/items/${itemId}`, {
        method: 'DELETE',
      })
      
      if (!response.ok) {
        throw new Error(`HTTP error! status: ${response.status}`)
      }
      
      setItems(prevItems => prevItems.filter(item => item.id !== itemId))
    } catch (err) {
      setError('Failed to delete item')
      console.error('Error deleting item:', err)
    }
  }

  // Fetch items on component mount
  useEffect(() => {
    fetchItems()
  }, [])

  return (
    <div className="app">
      <header className="app-header">
        <h1>React + FastAPI Items Manager</h1>
        <p>A simple full-stack application for managing items</p>
      </header>
      
      <main className="app-main">
        <div className="container">
          <AddItemForm 
            onAddItem={addItem} 
            loading={addingItem}
          />
          
          <ItemList 
            items={items}
            loading={loading}
            error={error}
            onDeleteItem={deleteItem}
          />
          
          {error && (
            <div className="retry-section">
              <button 
                onClick={fetchItems}
                className="retry-btn"
                disabled={loading}
              >
                {loading ? 'Retrying...' : 'Retry'}
              </button>
            </div>
          )}
        </div>
      </main>
    </div>
  )
}

export default App