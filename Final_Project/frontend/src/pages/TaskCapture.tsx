import React, { useState, useEffect } from 'react';
import { taskService } from '../services/taskService';
import { Button } from '../components/ui/Button';
import { Input } from '../components/ui/Input';
import { Card } from '../components/ui/Card';
import { LoadingSpinner } from '../components/ui/LoadingSpinner';
import type { Task } from '../types';
import styles from './TaskCapture.module.css';

export function TaskCapture() {
  const [tasks, setTasks] = useState<Task[]>([]);
  const [newTask, setNewTask] = useState('');
  const [loading, setLoading] = useState(true);
  const [submitting, setSubmitting] = useState(false);
  const [error, setError] = useState('');

  useEffect(() => {
    fetchTasks();
  }, []);

  const fetchTasks = async () => {
    try {
      setLoading(true);
      const data = await taskService.getTasks();
      setTasks(data);
    } catch (err) {
      setError('Failed to fetch tasks');
      console.error(err);
    } finally {
      setLoading(false);
    }
  };

  const handleCreateTask = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!newTask.trim()) return;

    try {
      setSubmitting(true);
      await taskService.createTask(newTask.trim());
      setNewTask('');
      await fetchTasks();
    } catch (err) {
      setError('Failed to create task');
      console.error(err);
    } finally {
      setSubmitting(false);
    }
  };

  const handleDeleteTask = async (taskId: number) => {
    try {
      await taskService.deleteTask(taskId);
      await fetchTasks();
    } catch (err) {
      setError('Failed to delete task');
      console.error(err);
    }
  };

  if (loading) {
    return <LoadingSpinner size="large" message="Loading tasks..." />;
  }

  return (
    <div className={styles.container}>
      <div className={styles.header}>
        <h2>Capture Tasks</h2>
        <p className={styles.subtitle}>
          Quickly capture all your tasks without worrying about organization
        </p>
      </div>

      <Card>
        <form onSubmit={handleCreateTask} className={styles.form}>
          <Input
            type="text"
            placeholder="Enter a new task..."
            value={newTask}
            onChange={setNewTask}
            disabled={submitting}
          />
          <Button type="submit" loading={submitting} disabled={submitting || !newTask.trim()}>
            Add Task
          </Button>
        </form>
      </Card>

      {error && <div className={styles.error}>{error}</div>}

      <div className={styles.taskList}>
        {tasks.length === 0 ? (
          <Card>
            <p className={styles.emptyState}>
              No tasks yet. Start by adding your first task above!
            </p>
          </Card>
        ) : (
          tasks.map((task) => (
            <Card key={task.id} className={styles.taskCard}>
              <div className={styles.taskItem}>
                <span className={styles.taskDescription}>{task.task_description}</span>
                <Button
                  variant="danger"
                  size="small"
                  onClick={() => handleDeleteTask(task.id)}
                >
                  Delete
                </Button>
              </div>
            </Card>
          ))
        )}
      </div>
    </div>
  );
}