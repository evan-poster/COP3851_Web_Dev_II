import React from 'react';
import type { ButtonProps } from '../../types';
import styles from './Button.module.css';

export function Button({
  variant = 'primary',
  size = 'medium',
  loading = false,
  disabled = false,
  onClick,
  type = 'button',
  children,
}: ButtonProps) {
  const className = [
    styles.button,
    styles[variant],
    styles[size],
    loading && styles.loading,
  ]
    .filter(Boolean)
    .join(' ');

  return (
    <button
      type={type}
      className={className}
      onClick={onClick}
      disabled={disabled || loading}
    >
      {loading ? (
        <>
          <span className={styles.spinner}></span>
          <span>Loading...</span>
        </>
      ) : (
        children
      )}
    </button>
  );
}