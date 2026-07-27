# LLM Output

=== FILE: src/App.jsx ===
import React, { useState, useEffect, useCallback, useRef } from 'react';
import { HashRouter, useNavigate } from 'react-router-dom';
import { ToastContainer } from 'react-toastify';
import { FiPlus } from 'lucide-react';
import { clsx } from 'clsx';
import 'tailwindcss/base.css';
import 'tailwindcss/components.css';
import 'tailwindcss/utilities.css';

const BASE_URL = import.meta.env.VITE_API_URL || "http://localhost:8000";

const api = {
  async getItems() {
    try {
      const response = await fetch(`${BASE_URL}/items`);
      const data = await response.json();
      return Array.isArray(data) ? data : (data?.items || []);
    } catch (error) {
      console.error(error);
      return [];
    }
  },
  async createItem(item) {
    try {
      const response = await fetch(`${BASE_URL}/items`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(item),
      });
      const data = await response.json();
      return data;
    } catch (error) {
      console.error(error);
      return null;
    }
  },
};

const App = () => {
  const navigate = useNavigate();
  const [items, setItems] = useState([]);
  const [columns, setColumns] = useState(['To Do', 'In Progress', 'Review', 'Done']);
  const [selectedColumn, setSelectedColumn] = useState(null);
  const [modalOpen, setModalOpen] = useState(false);
  const [newItem, setNewItem] = useState({ title: '', priority: 'Low', assignee: '' });

  useEffect(() => {
    const fetchItems = async () => {
      const data = await api.getItems();
      setItems(data);
    };
    fetchItems();
  }, []);

  const handleCreateItem = async (item) => {
    const data = await api.createItem(item);
    if (data) {
      setItems((prevItems) => [...prevItems, data]);
      setModalOpen(false);
      setNewItem({ title: '', priority: 'Low', assignee: '' });
    }
  };

  const handleDragStart = (event, item) => {
    event.dataTransfer.setData('item', JSON.stringify(item));
  };

  const handleDrop = (event, column) => {
    event.preventDefault();
    const item = JSON.parse(event.dataTransfer.getData('item'));
    const updatedItems = items.map((i) => {
      if (i.id === item.id) {
        return { ...i, column };
      }
      return i;
    });
    setItems(updatedItems);
  };

  const handleDragOver = (event) => {
    event.preventDefault();
  };

  const handleColumnClick = (column) => {
    setSelectedColumn(column);
  };

  const handleModalClose = () => {
    setModalOpen(false);
  };

  const handleModalOpen = () => {
    setModalOpen(true);
  };

  const handleInputChange = (event) => {
    setNewItem((prevItem) => ({ ...prevItem, [event.target.name]: event.target.value }));
  };

  const handlePriorityChange = (event) => {
    setNewItem((prevItem) => ({ ...prevItem, priority: event.target.value }));
  };

  const handleAssigneeChange = (event) => {
    setNewItem((prevItem) => ({ ...prevItem, assignee: event.target.value }));
  };

  const filteredItems = items.filter((item) => item.column === selectedColumn);

  return (
    <HashRouter>
      <div className="h-screen flex flex-col">
        <header className="bg-gray-900 text-white p-4 flex justify-between">
          <h1 className="text-2xl font-bold">Sprint Tracker</h1>
          <button
            className="bg-blue-500 hover:bg-blue-700 text-white font-bold py-2 px-4 rounded"
            onClick={handleModalOpen}
          >
            <FiPlus className="inline-block mr-2" size={20} />
            Add Card
          </button>
        </header>
        <main className="flex-1 overflow-y-auto p-4">
          <div className="flex flex-wrap justify-center">
            {columns.map((column, index) => (
              <div
                key={index}
                className={clsx(
                  'w-full md:w-1/4 xl:w-1/4 p-4 bg-gray-100 rounded',
                  'transition-all duration-300 hover:scale-105',
                  {
                    'bg-blue-100': column === selectedColumn,
                  }
                )}
                onClick={() => handleColumnClick(column)}
                onDragOver={handleDragOver}
                onDrop={(event) => handleDrop(event, column)}
              >
                <h2 className="text-lg font-bold">{column}</h2>
                <p className="text-sm text-gray-500">
                  {items.filter((item) => item.column === column).length} cards
                </p>
                <ul>
                  {items
                    .filter((item) => item.column === column)
                    .map((item, index) => (
                      <li
                        key={index}
                        className="bg-white rounded p-2 mb-2"
                        draggable
                        onDragStart={(event) => handleDragStart(event, item)}
                      >
                        <h3 className="text-lg font-bold">{item.title}</h3>
                        <p className="text-sm text-gray-500">
                          Priority: {item.priority}
                        </p>
                        <p className="text-sm text-gray-500">
                          Assignee: {item.assignee}
                        </p>
                      </li>
                    ))}
                </ul>
              </div>
            ))}
          </div>
        </main>
        {modalOpen && (
          <div
            className="fixed top-0 left-0 w-full h-full bg-gray-900 bg-opacity-50 flex justify-center items-center"
            onClick={handleModalClose}
          >
            <div
              className="bg-white rounded p-4"
              onClick={(event) => event.stopPropagation()}
            >
              <h2 className="text-lg font-bold">Add Card</h2>
              <form>
                <label className="block text-sm font-bold mb-2">Title</label>
                <input
                  type="text"
                  name="title"
                  value={newItem.title}
                  onChange={handleInputChange}
                  className="block w-full p-2 border border-gray-400 rounded"
                />
                <label className="block text-sm font-bold mb-2 mt-4">Priority</label>
                <select
                  name="priority"
                  value={newItem.priority}
                  onChange={handlePriorityChange}
                  className="block w-full p-2 border border-gray-400 rounded"
                >
                  <option value="Low">Low</option>
                  <option value="Medium">Medium</option>
                  <option value="High">High</option>
                </select>
                <label className="block text-sm font-bold mb-2 mt-4">Assignee</label>
                <input
                  type="text"
                  name="assignee"
                  value={newItem.assignee}
                  onChange={handleAssigneeChange}
                  className="block w-full p-2 border border-gray-400 rounded"
                />
                <button
                  className="bg-blue-500 hover:bg-blue-700 text-white font-bold py-2 px-4 rounded mt-4"
                  onClick={(event) => {
                    event.preventDefault();
                    handleCreateItem(newItem);
                  }}
                >
                  Add Card
                </button>
              </form>
            </div>
          </div>
        )}
        <ToastContainer />
      </div>
    </HashRouter>
  );
};

export default App;
=== END ===