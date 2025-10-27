import React, { useState, useEffect } from 'react';
import { taskService } from '../services/taskService';
import { Button } from '../components/ui/Button';
import { Card } from '../components/ui/Card';
import { LoadingSpinner } from '../components/ui/LoadingSpinner';
import type { Task } from '../types';
import styles from './TaskExecute.module.css';

export function TaskExecute() {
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

  const handleCompleteTask = async (taskId: number) => {
    try {
      await taskService.deleteTask(taskId);
      await fetchTasks();
    } catch (err) {
      console.error(err);
    }
  };

  if (loading) {
    return <LoadingSpinner size="large" message="Loading tasks..." />;
  }

  return (
    <div className={styles.container}>
      <div className={styles.header}>
        <h2>Execute Tasks</h2>
        <p className={styles.subtitle}>
          Focus on completing your tasks one at a time
        </p>
      </div>

      {tasks.length === 0 ? (
        <Card>
          <p className={styles.emptyState}>
            No tasks to execute. Create some tasks in Capture mode!
          </p>
        </Card>
      ) : (
        <div className={styles.taskList}>
          {tasks.map((task) => (
            <Card key={task.id} className={styles.taskCard}>
              <div className={styles.taskItem}>
                <div className={styles.taskContent}>
                  <h3 className={styles.taskDescription}>{task.task_description}</h3>
                  <p className={styles.taskMeta}>
                    Created: {new Date(task.created_at).toLocaleDateString()}
                  </p>
                </div>
                <Button
                  variant="primary"
                  onClick={() => handleCompleteTask(task.id)}
                >
                  Complete
                </Button>
              </div>
            </Card>
          ))}
        </div>
      )}
    </div>
  );
}