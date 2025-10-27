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
  const [selectedTaskId, setSelectedTaskId] = useState<number | null>(null);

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
      setSelectedTaskId(null);
      await fetchTasks();
    } catch (err) {
      console.error(err);
    }
  };

  // Get leaf tasks (tasks with no children)
  const getLeafTasks = (): Task[] => {
    const taskIds = new Set(tasks.map(t => t.id));
    const parentIds = new Set(tasks.map(t => t.parent_task_id).filter(id => id !== null));
    
    // A leaf task is one that has no children (its ID is not in parentIds)
    return tasks.filter(task => !parentIds.has(task.id));
  };

  // Get top-level leaf tasks (leaf tasks with no parent or orphaned parent)
  const getTopLevelLeafTasks = (): Task[] => {
    const existingTaskIds = new Set(tasks.map(t => t.id));
    const leafTasks = getLeafTasks();
    
    return leafTasks.filter(task => 
      task.parent_task_id === null || 
      !existingTaskIds.has(task.parent_task_id)
    );
  };

  // Get the task to focus on
  const getFocusTask = (): Task | null => {
    const topLevelLeafs = getTopLevelLeafTasks();
    
    if (topLevelLeafs.length === 0) return null;
    
    // If user has selected a task, return it
    if (selectedTaskId) {
      const selected = topLevelLeafs.find(t => t.id === selectedTaskId);
      if (selected) return selected;
    }
    
    // If only one task, auto-select it
    if (topLevelLeafs.length === 1) {
      return topLevelLeafs[0];
    }
    
    // Multiple tasks available, need user to choose
    return null;
  };

  const topLevelLeafTasks = getTopLevelLeafTasks();
  const focusTask = getFocusTask();
  const needsSelection = topLevelLeafTasks.length > 1 && !selectedTaskId;

  if (loading) {
    return <LoadingSpinner size="large" message="Loading tasks..." />;
  }

  if (tasks.length === 0) {
    return (
      <div className={styles.container}>
        <div className={styles.header}>
          <h2>Execute Tasks</h2>
          <p className={styles.subtitle}>
            Focus on completing your tasks one at a time
          </p>
        </div>
        <Card>
          <p className={styles.emptyState}>
            No tasks to execute. Create some tasks in Capture mode!
          </p>
        </Card>
      </div>
    );
  }

  return (
    <div className={styles.container}>
      <div className={styles.header}>
        <h2>Execute Tasks</h2>
        <p className={styles.subtitle}>
          Focus on completing your next actionable task
        </p>
      </div>

      {needsSelection ? (
        <div className={styles.selectionMode}>
          <Card>
            <h3 className={styles.selectionTitle}>Choose Your Next Task</h3>
            <p className={styles.selectionSubtitle}>
              You have {topLevelLeafTasks.length} tasks ready to work on. Select one to focus:
            </p>
            <div className={styles.taskSelection}>
              {topLevelLeafTasks.map((task) => (
                <Card key={task.id} className={styles.selectionCard}>
                  <div className={styles.selectionItem}>
                    <div className={styles.taskContent}>
                      <h4 className={styles.taskDescription}>{task.task_description}</h4>
                      <p className={styles.taskMeta}>
                        Created: {new Date(task.created_at).toLocaleDateString()}
                      </p>
                    </div>
                    <Button onClick={() => setSelectedTaskId(task.id)}>
                      Focus on This
                    </Button>
                  </div>
                </Card>
              ))}
            </div>
          </Card>
        </div>
      ) : focusTask ? (
        <div className={styles.focusMode}>
          <Card className={styles.focusCard}>
            <div className={styles.focusHeader}>
              <h3 className={styles.focusTitle}>Current Focus</h3>
              {topLevelLeafTasks.length > 1 && (
                <Button 
                  variant="secondary" 
                  size="small" 
                  onClick={() => setSelectedTaskId(null)}
                >
                  Choose Different Task
                </Button>
              )}
            </div>
            <div className={styles.taskItem}>
              <div className={styles.taskContent}>
                <h3 className={styles.taskDescription}>{focusTask.task_description}</h3>
                <p className={styles.taskMeta}>
                  Created: {new Date(focusTask.created_at).toLocaleDateString()}
                </p>
              </div>
              <Button
                variant="primary"
                onClick={() => handleCompleteTask(focusTask.id)}
              >
                Complete Task
              </Button>
            </div>
          </Card>
        </div>
      ) : (
        <Card>
          <p className={styles.emptyState}>
            All your top-level tasks have subtasks. Complete the subtasks first in the Plan view!
          </p>
        </Card>
      )}
    </div>
  );
}