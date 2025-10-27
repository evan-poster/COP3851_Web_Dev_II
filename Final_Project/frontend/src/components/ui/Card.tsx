import React from 'react';
import type { CardProps } from '../../types';
import styles from './Card.module.css';

export function Card({ children, className = '' }: CardProps) {
  return (
    <div className={`${styles.card} ${className}`}>
      {children}
    </div>
  );
}