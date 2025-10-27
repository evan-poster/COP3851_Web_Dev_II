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
    const parentIds = new Set(tasks.map(t => t.parent_task_id).filter(id => id !== null));
    
    // A leaf task is one that has no children (its ID is not in parentIds)
    return tasks.filter(task => !parentIds.has(task.id));
  };

  // Calculate depth of each task in the tree
  const getTaskDepth = (taskId: number, visited = new Set<number>()): number => {
    if (visited.has(taskId)) return 0; // Prevent infinite loops
    visited.add(taskId);
    
    const task = tasks.find(t => t.id === taskId);
    if (!task || task.parent_task_id === null) return 0;
    
    const parentExists = tasks.some(t => t.id === task.parent_task_id);
    if (!parentExists) return 0; // Orphaned task
    
    return 1 + getTaskDepth(task.parent_task_id, visited);
  };

  // Get the deepest leaf tasks (tasks at the maximum depth with no children)
  const getDeepestLeafTasks = (): Task[] => {
    const leafTasks = getLeafTasks();
    if (leafTasks.length === 0) return [];
    
    // Calculate depth for each leaf task
    const tasksWithDepth = leafTasks.map(task => ({
      task,
      depth: getTaskDepth(task.id)
    }));
    
    // Find maximum depth
    const maxDepth = Math.max(...tasksWithDepth.map(t => t.depth));
    
    // Return all tasks at maximum depth
    return tasksWithDepth
      .filter(t => t.depth === maxDepth)
      .map(t => t.task);
  };

  // Get the task to focus on
  const getFocusTask = (): Task | null => {
    const deepestLeafs = getDeepestLeafTasks();
    
    if (deepestLeafs.length === 0) return null;
    
    // If user has selected a task, return it
    if (selectedTaskId) {
      const selected = deepestLeafs.find(t => t.id === selectedTaskId);
      if (selected) return selected;
    }
    
    // If only one task, auto-select it
    if (deepestLeafs.length === 1) {
      return deepestLeafs[0];
    }
    
    // Multiple tasks available, need user to choose
    return null;
  };

  const deepestLeafTasks = getDeepestLeafTasks();
  const focusTask = getFocusTask();
  const needsSelection = deepestLeafTasks.length > 1 && !selectedTaskId;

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
              You have {deepestLeafTasks.length} deepest tasks ready to work on. Select one to focus:
            </p>
            <div className={styles.taskSelection}>
              {deepestLeafTasks.map((task) => (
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
              <h3 className={styles.focusTitle}>Current Focus (Deepest Task)</h3>
              {deepestLeafTasks.length > 1 && (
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
            No actionable tasks found. All tasks may have subtasks that need to be completed first!
          </p>
        </Card>
      )}
    </div>
  );
}