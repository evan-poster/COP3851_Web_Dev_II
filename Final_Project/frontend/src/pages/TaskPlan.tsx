import React, { useState, useEffect } from 'react';
import { taskService } from '../services/taskService';
import { Card } from '../components/ui/Card';
import { LoadingSpinner } from '../components/ui/LoadingSpinner';
import type { Task } from '../types';
import styles from './TaskPlan.module.css';

export function TaskPlan() {
  const [tasks, setTasks] = useState<Task[]>([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    fetchTasks();
  }, []);

  const fetchTasks = async () => {
    try {
      setLoading(true);
      const data = await taskService.getTasks();
      setTasks(data);
    } catch (err) {
      console.error(err);
    } finally {
      setLoading(false);
    }
  };

  const buildTaskTree = (parentId: number | null = null): Task[] => {
    return tasks.filter(task => task.parent_task_id === parentId);
  };

  const renderTaskTree = (parentId: number | null = null, level: number = 0): React.ReactNode => {
    const childTasks = buildTaskTree(parentId);
    
    if (childTasks.length === 0) return null;

    return (
      <ul className={styles.taskTree}>
        {childTasks.map(task => (
          <li key={task.id} style={{ marginLeft: `${level * 20}px` }}>
            <Card className={styles.taskCard}>
              <div className={styles.taskItem}>
                <span className={styles.taskDescription}>{task.task_description}</span>
              </div>
            </Card>
            {renderTaskTree(task.id, level + 1)}
          </li>
        ))}
      </ul>
    );
  };

  if (loading) {
    return <LoadingSpinner size="large" message="Loading tasks..." />;
  }

  return (
    <div className={styles.container}>
      <div className={styles.header}>
        <h2>Plan Tasks</h2>
        <p className={styles.subtitle}>
          Organize your tasks hierarchically
        </p>
      </div>

      {tasks.length === 0 ? (
        <Card>
          <p className={styles.emptyState}>
            No tasks to plan. Create some tasks in Capture mode first!
          </p>
        </Card>
      ) : (
        renderTaskTree()
      )}
    </div>
  );
}