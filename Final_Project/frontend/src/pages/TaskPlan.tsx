import React, { useState, useEffect } from 'react';
import { taskService } from '../services/taskService';
import { Button } from '../components/ui/Button';
import { Card } from '../components/ui/Card';
import { LoadingSpinner } from '../components/ui/LoadingSpinner';
import type { Task } from '../types';
import styles from './TaskPlan.module.css';

export function TaskPlan() {
  const [tasks, setTasks] = useState<Task[]>([]);
  const [loading, setLoading] = useState(true);
  const [editingTaskId, setEditingTaskId] = useState<number | null>(null);
  const [editParentId, setEditParentId] = useState<number | null>(null);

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

  const handleEditTask = (task: Task) => {
    setEditingTaskId(task.id);
    setEditParentId(task.parent_task_id);
  };

  const handleSaveTask = async (task: Task) => {
    try {
      await taskService.updateTask(task.id, task.task_description, editParentId);
      setEditingTaskId(null);
      setEditParentId(null);
      await fetchTasks();
    } catch (err) {
      console.error(err);
    }
  };

  const handleCancelEdit = () => {
    setEditingTaskId(null);
    setEditParentId(null);
  };

  const buildTaskTree = (parentId: number | null = null): Task[] => {
    // Get all task IDs that exist
    const existingTaskIds = new Set(tasks.map(t => t.id));
    
    // For top level (parentId === null), include:
    // 1. Tasks with no parent (parent_task_id === null)
    // 2. Orphaned tasks (parent_task_id points to non-existent task)
    if (parentId === null) {
      return tasks.filter(task =>
        task.parent_task_id === null ||
        (task.parent_task_id !== null && !existingTaskIds.has(task.parent_task_id))
      );
    }
    
    // For other levels, only return direct children
    return tasks.filter(task => task.parent_task_id === parentId);
  };

  const getAvailableParents = (currentTaskId: number): Task[] => {
    // Filter out the current task and its descendants to prevent circular references
    const descendants = new Set<number>();
    const findDescendants = (taskId: number) => {
      descendants.add(taskId);
      tasks.filter(t => t.parent_task_id === taskId).forEach(t => findDescendants(t.id));
    };
    findDescendants(currentTaskId);
    
    return tasks.filter(t => !descendants.has(t.id));
  };

  const renderTaskTree = (parentId: number | null = null, level: number = 0): React.ReactNode => {
    const childTasks = buildTaskTree(parentId);
    
    if (childTasks.length === 0) return null;

    return (
      <ul className={styles.taskTree}>
        {childTasks.map(task => (
          <li key={task.id} style={{ marginLeft: `${level * 20}px` }}>
            <Card className={styles.taskCard}>
              {editingTaskId === task.id ? (
                <div className={styles.editMode}>
                  <div className={styles.taskInfo}>
                    <span className={styles.taskDescription}>{task.task_description}</span>
                  </div>
                  <div className={styles.editControls}>
                    <label className={styles.label}>
                      Parent Task:
                      <select
                        value={editParentId ?? ''}
                        onChange={(e) => setEditParentId(e.target.value ? parseInt(e.target.value) : null)}
                        className={styles.select}
                      >
                        <option value="">No parent (top level)</option>
                        {getAvailableParents(task.id).map(t => (
                          <option key={t.id} value={t.id}>
                            {t.task_description}
                          </option>
                        ))}
                      </select>
                    </label>
                    <div className={styles.buttonGroup}>
                      <Button size="small" onClick={() => handleSaveTask(task)}>
                        Save
                      </Button>
                      <Button size="small" variant="secondary" onClick={handleCancelEdit}>
                        Cancel
                      </Button>
                    </div>
                  </div>
                </div>
              ) : (
                <div className={styles.taskItem}>
                  <span className={styles.taskDescription}>{task.task_description}</span>
                  <Button size="small" variant="secondary" onClick={() => handleEditTask(task)}>
                    Organize
                  </Button>
                </div>
              )}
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
          Organize your tasks hierarchically by setting parent-child relationships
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