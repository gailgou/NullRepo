import { create } from 'zustand';
import { persist } from 'zustand/middleware';

export const useAuthStore = create(
  persist(
    (set) => ({
      user: null,
      isAuthenticated: false,
      isLoading: false,
      
      setUser: (user) => set({ user, isAuthenticated: !!user }),
      
      setLoading: (loading) => set({ isLoading: loading }),
      
      login: (user) => set({ user, isAuthenticated: true }),
      
      logout: () => set({ user: null, isAuthenticated: false }),
      
      updateProfile: (updates) => 
        set((state) => ({
          user: state.user ? { ...state.user, ...updates } : null
        }))
    }),
    {
      name: 'auth-storage',
      partialize: (state) => ({ user: state.user, isAuthenticated: state.isAuthenticated })
    }
  )
);

export const useLedgerStore = create(
  persist(
    (set, get) => ({
      ledgers: [],
      currentLedger: null,
      isLoading: false,
      
      setLedgers: (ledgers) => set({ ledgers }),
      
      setCurrentLedger: (ledger) => set({ currentLedger: ledger }),
      
      setLoading: (loading) => set({ isLoading: loading }),
      
      addLedger: (ledger) => 
        set((state) => ({
          ledgers: [...state.ledgers, ledger]
        })),
      
      updateLedger: (ledgerId, updates) =>
        set((state) => ({
          ledgers: state.ledgers.map((l) =>
            l._id === ledgerId ? { ...l, ...updates } : l
          ),
          currentLedger: state.currentLedger?._id === ledgerId
            ? { ...state.currentLedger, ...updates }
            : state.currentLedger
        })),
      
      removeLedger: (ledgerId) =>
        set((state) => ({
          ledgers: state.ledgers.filter((l) => l._id !== ledgerId),
          currentLedger: state.currentLedger?._id === ledgerId
            ? null
            : state.currentLedger
        })),
      
      getDefaultLedger: () => {
        const { ledgers } = get();
        return ledgers.find((l) => l.isDefault) || ledgers[0] || null;
      }
    }),
    {
      name: 'ledger-storage',
      partialize: (state) => ({ currentLedger: state.currentLedger })
    }
  )
);

export const useCategoryStore = create((set) => ({
  incomeCategories: [],
  expenseCategories: [],
  isLoading: false,
  
  setCategories: (income, expense) => 
    set({ incomeCategories: income, expenseCategories: expense }),
  
  setLoading: (loading) => set({ isLoading: loading }),
  
  addCategory: (category) =>
    set((state) => ({
      incomeCategories: category.type === 'income'
        ? [...state.incomeCategories, category]
        : state.incomeCategories,
      expenseCategories: category.type === 'expense'
        ? [...state.expenseCategories, category]
        : state.expenseCategories
    })),
  
  updateCategory: (categoryId, updates) =>
    set((state) => {
      const updatedIncome = state.incomeCategories.map((c) =>
        c._id === categoryId ? { ...c, ...updates } : c
      );
      const updatedExpense = state.expenseCategories.map((c) =>
        c._id === categoryId ? { ...c, ...updates } : c
      );
      return {
        incomeCategories: updatedIncome,
        expenseCategories: updatedExpense
      };
    }),
  
  removeCategory: (categoryId, type) =>
    set((state) => ({
      incomeCategories: type === 'income'
        ? state.incomeCategories.filter((c) => c._id !== categoryId)
        : state.incomeCategories,
      expenseCategories: type === 'expense'
        ? state.expenseCategories.filter((c) => c._id !== categoryId)
        : state.expenseCategories
    }))
}));
