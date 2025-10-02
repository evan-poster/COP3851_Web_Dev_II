import React, { useState } from 'react'

const AddItemForm = ({ onAddItem, loading }) => {
  const [itemName, setItemName] = useState('')
  const [error, setError] = useState('')

  const handleSubmit = async (e) => {
    e.preventDefault()
    
    // Validate input
    if (!itemName.trim()) {
      setError('Item name cannot be empty')
      return
    }

    try {
      setError('')
      await onAddItem(itemName.trim())
      setItemName('') // Clear form on success
    } catch (err) {
      setError(err.message || 'Failed to add item')
    }
  }

  const handleInputChange = (e) => {
    setItemName(e.target.value)
    if (error) {
      setError('') // Clear error when user starts typing
    }
  }

  return (
    <div className="add-item-form">
      <h2>Add New Item</h2>
      <form onSubmit={handleSubmit}>
        <div className="form-group">
          <input
            type="text"
            value={itemName}
            onChange={handleInputChange}
            placeholder="Enter item name..."
            disabled={loading}
            className={error ? 'error' : ''}
          />
          <button 
            type="submit" 
            disabled={loading || !itemName.trim()}
            className="add-btn"
          >
            {loading ? 'Adding...' : 'Add Item'}
          </button>
        </div>
        {error && <div className="error-message">{error}</div>}
      </form>
    </div>
  )
}

export default AddItemForm