export interface User {
  id: number;
  username: string;
  email: string;
  password: string;
  avatar: string | null;
  bio: string | null;
  created_at: string;
  updated_at: string;
}

export interface Hobby {
  id: number;
  name: string;
  description: string | null;
  icon: string | null;
  color: string | null;
  created_at: string;
}

export interface UserHobby {
  id: number;
  user_id: number;
  hobby_id: number;
  created_at: string;
}

export interface Group {
  id: number;
  name: string;
  description: string | null;
  hobby_id: number;
  creator_id: number;
  max_members: number;
  created_at: string;
}

export interface GroupWithDetails extends Group {
  member_count?: number;
  creator_name?: string;
  creator_avatar?: string;
}

export interface GroupMember {
  id: number;
  group_id: number;
  user_id: number;
  role: string;
  joined_at: string;
}

export interface GroupMemberWithUser extends GroupMember {
  username: string;
  avatar: string | null;
}

export interface Post {
  id: number;
  title: string;
  content: string;
  user_id: number;
  hobby_id: number | null;
  group_id: number | null;
  images: string | null;
  created_at: string;
  updated_at: string;
}

export interface Topic {
  id: number;
  title: string;
  content: string;
  user_id: number;
  hobby_id: number | null;
  group_id: number | null;
  views: number;
  created_at: string;
  updated_at: string;
}

export interface TopicReply {
  id: number;
  topic_id: number;
  user_id: number;
  content: string;
  parent_id: number | null;
  created_at: string;
}

export interface Event {
  id: number;
  title: string;
  description: string;
  user_id: number;
  hobby_id: number | null;
  group_id: number | null;
  location: string;
  event_date: string;
  max_participants: number;
  current_participants: number;
  created_at: string;
}

export interface EventRegistration {
  id: number;
  event_id: number;
  user_id: number;
  status: string;
  registered_at: string;
}

export interface Comment {
  id: number;
  content: string;
  user_id: number;
  post_id: number | null;
  topic_id: number | null;
  event_id: number | null;
  parent_id: number | null;
  created_at: string;
}

export interface Like {
  id: number;
  user_id: number;
  post_id: number | null;
  comment_id: number | null;
  topic_id: number | null;
  event_id: number | null;
  created_at: string;
}

export interface ApiResponse<T> {
  success: boolean;
  data?: T;
  message?: string;
}

export interface RegisterRequest {
  username: string;
  email: string;
  password: string;
}

export interface LoginRequest {
  email: string;
  password: string;
}

export interface CreatePostRequest {
  title: string;
  content: string;
  hobbyId?: number;
  groupId?: number;
  images?: string;
}

export interface CreateTopicRequest {
  title: string;
  content: string;
  hobbyId?: number;
  groupId?: number;
}

export interface CreateEventRequest {
  title: string;
  description: string;
  hobbyId?: number;
  groupId?: number;
  location: string;
  eventDate: string;
  maxParticipants: number;
}

export interface CreateGroupRequest {
  name: string;
  description: string;
  hobbyId: number;
  maxMembers: number;
}
