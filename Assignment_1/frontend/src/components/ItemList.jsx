import React from 'react'

const ItemList = ({ items, loading, error, onDeleteItem }) => {
  if (loading) {
    return <div className="loading">Loading items...</div>
  }

  if (error) {
    return <div className="error">Error: {error}</div>
  }

  if (items.length === 0) {
    return <div className="empty">No items found. Add some items to get started!</div>
  }

  return (
    <div className="item-list">
      <h2>Items List</h2>
      <ul>
        {items.map((item) => (
          <li key={item.id} className="item">
            <span className="item-name">{item.name}</span>
            {onDeleteItem && (
              <button 
                className="delete-btn"
                onClick={() => onDeleteItem(item.id)}
                aria-label={`Delete ${item.name}`}
              >
                Delete
              </button>
            )}
          </li>
        ))}
      </ul>
    </div>
  )
}

export default ItemList