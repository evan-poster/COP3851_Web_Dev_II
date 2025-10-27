import api from './api';
import type { Task, TaskCreateRequest, TaskUpdateRequest } from '../types';

export const taskService = {
  /**
   * Fetch all tasks for the authenticated user
   */
  async getTasks(): Promise<Task[]> {
    const response = await api.get<Task[]>('/tasks');
    return response.data;
  },

  /**
   * Create a new task
   */
  async createTask(taskDescription: string, parentTaskId: number | null = null): Promise<Task> {
    const response = await api.post<Task>('/tasks', {
      task_description: taskDescription,
      parent_task_id: parentTaskId,
      user_id: 0, // Backend will override this with authenticated user's ID
    });
    return response.data;
  },

  /**
   * Update an existing task
   */
  async updateTask(
    taskId: number,
    taskDescription: string,
    parentTaskId: number | null
  ): Promise<Task> {
    const response = await api.put<Task>(`/tasks/${taskId}`, {
      task_description: taskDescription,
      parent_task_id: parentTaskId,
      user_id: 0, // Backend will verify this matches authenticated user
    });
    return response.data;
  },

  /**
   * Delete a task
   */
  async deleteTask(taskId: number): Promise<void> {
    await api.delete(`/tasks/${taskId}`);
  },
};