import React from 'react';
import { NavLink } from 'react-router-dom';
import { useAuth } from '../../contexts/AuthContext';
import { Button } from '../ui/Button';
import styles from './Navbar.module.css';

export function Navbar() {
  const { user, logout } = useAuth();

  return (
    <nav className={styles.navbar}>
      <div className={styles.container}>
        <div className={styles.brand}>
          <h1 className={styles.logo}>Laser Tasks</h1>
        </div>

        <div className={styles.nav}>
          <NavLink
            to="/capture"
            className={({ isActive }) =>
              isActive ? `${styles.navLink} ${styles.active}` : styles.navLink
            }
          >
            Capture
          </NavLink>
          <NavLink
            to="/plan"
            className={({ isActive }) =>
              isActive ? `${styles.navLink} ${styles.active}` : styles.navLink
            }
          >
            Plan
          </NavLink>
          <NavLink
            to="/execute"
            className={({ isActive }) =>
              isActive ? `${styles.navLink} ${styles.active}` : styles.navLink
            }
          >
            Execute
          </NavLink>
        </div>

        <div className={styles.userSection}>
          <span className={styles.username}>
            {user?.username || 'User'}
          </span>
          <Button variant="secondary" size="small" onClick={logout}>
            Logout
          </Button>
        </div>
      </div>
    </nav>
  );
}