import React, { useState, useEffect } from 'react';
import './App.css';

function App() {
  const [courses, setCourses] = useState([]);
  const [loading, setLoading] = useState(false);
  const [searchHistory, setSearchHistory] = useState([]);
  const [universities, setUniversities] = useState([]);
  const [error, setError] = useState('');

  const BACKEND_URL = process.env.REACT_APP_BACKEND_URL || 'http://localhost:8001';

  useEffect(() => {
    fetchUniversities();
    fetchSearchHistory();
  }, []);

  const fetchUniversities = async () => {
    try {
      const response = await fetch(`${BACKEND_URL}/api/universities`);
      const data = await response.json();
      setUniversities(data.universities);
    } catch (err) {
      console.error('Error fetching universities:', err);
    }
  };

  const fetchSearchHistory = async () => {
    try {
      const response = await fetch(`${BACKEND_URL}/api/search-history`);
      const data = await response.json();
      setSearchHistory(data.searches);
    } catch (err) {
      console.error('Error fetching search history:', err);
    }
  };

  const searchCourses = async () => {
    setLoading(true);
    setError('');
    setCourses([]);

    try {
      const response = await fetch(`${BACKEND_URL}/api/search-courses`, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
      });

      if (!response.ok) {
        throw new Error(`HTTP error! status: ${response.status}`);
      }

      const data = await response.json();
      setCourses(data.courses);
      
      if (data.courses.length === 0) {
        setError('Nenhum curso com inscrições abertas foi encontrado no momento.');
      }

      // Refresh search history
      fetchSearchHistory();
    } catch (err) {
      setError(`Erro ao buscar cursos: ${err.message}`);
      console.error('Search error:', err);
    } finally {
      setLoading(false);
    }
  };

  const formatDate = (dateString) => {
    if (!dateString) return '';
    try {
      return new Date(dateString).toLocaleDateString('pt-BR');
    } catch {
      return dateString;
    }
  };

  return (
    <div className="min-h-screen bg-gradient-to-br from-blue-50 to-indigo-100">
      <div className="container mx-auto px-4 py-8">
        {/* Header */}
        <div className="text-center mb-12">
          <h1 className="text-4xl font-bold text-gray-800 mb-4">
            🎓 Finder de Cursos Ceará
          </h1>
          <p className="text-xl text-gray-600 max-w-2xl mx-auto">
            Descubra cursos de especialização e extensão com inscrições abertas nas universidades públicas cearenses
          </p>
        </div>

        {/* Universities Info */}
        <div className="bg-white rounded-lg shadow-md p-6 mb-8">
          <h2 className="text-2xl font-semibold text-gray-800 mb-4">
            🏛️ Universidades Monitoradas
          </h2>
          <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
            {universities.map((uni) => (
              <div key={uni.code} className="bg-blue-50 rounded-lg p-4">
                <div className="font-semibold text-blue-800">{uni.code}</div>
                <div className="text-sm text-gray-600">{uni.name}</div>
              </div>
            ))}
          </div>
        </div>

        {/* Search Section */}
        <div className="bg-white rounded-lg shadow-md p-8 mb-8">
          <div className="text-center">
            <h2 className="text-2xl font-semibold text-gray-800 mb-6">
              🔍 Buscar Cursos Disponíveis
            </h2>
            <p className="text-gray-600 mb-6">
              Clique no botão abaixo para iniciar uma busca em tempo real por cursos com inscrições abertas
            </p>
            <button
              onClick={searchCourses}
              disabled={loading}
              className="bg-gradient-to-r from-blue-500 to-indigo-600 hover:from-blue-600 hover:to-indigo-700 
                         text-white font-bold py-3 px-8 rounded-lg transition-all duration-200 
                         transform hover:scale-105 disabled:opacity-50 disabled:cursor-not-allowed
                         shadow-lg"
            >
              {loading ? (
                <span className="flex items-center">
                  <svg className="animate-spin -ml-1 mr-3 h-5 w-5 text-white" xmlns="http://www.w3.org/2000/svg" fill="none" viewBox="0 0 24 24">
                    <circle className="opacity-25" cx="12" cy="12" r="10" stroke="currentColor" strokeWidth="4"></circle>
                    <path className="opacity-75" fill="currentColor" d="M4 12a8 8 0 018-8V0C5.373 0 0 5.373 0 12h4zm2 5.291A7.962 7.962 0 014 12H0c0 3.042 1.135 5.824 3 7.938l3-2.647z"></path>
                  </svg>
                  Buscando cursos...
                </span>
              ) : (
                '🚀 Iniciar Busca'
              )}
            </button>
          </div>
        </div>

        {/* Error Message */}
        {error && (
          <div className="bg-red-100 border border-red-400 text-red-700 px-4 py-3 rounded-lg mb-8">
            <div className="flex">
              <div className="py-1">
                <svg className="fill-current h-6 w-6 text-red-500 mr-4" xmlns="http://www.w3.org/2000/svg" viewBox="0 0 20 20">
                  <path d="M2.93 17.07A10 10 0 1 1 17.07 2.93 10 10 0 0 1 2.93 17.07zm12.73-1.41A8 8 0 1 0 4.34 4.34a8 8 0 0 0 11.32 11.32zM9 11V9h2v6H9v-4zm0-6h2v2H9V5z"/>
                </svg>
              </div>
              <div>
                <p className="font-bold">Atenção!</p>
                <p className="text-sm">{error}</p>
              </div>
            </div>
          </div>
        )}

        {/* Loading State */}
        {loading && (
          <div className="bg-blue-100 border border-blue-400 text-blue-700 px-4 py-3 rounded-lg mb-8">
            <div className="flex items-center">
              <svg className="animate-spin -ml-1 mr-3 h-6 w-6 text-blue-500" xmlns="http://www.w3.org/2000/svg" fill="none" viewBox="0 0 24 24">
                <circle className="opacity-25" cx="12" cy="12" r="10" stroke="currentColor" strokeWidth="4"></circle>
                <path className="opacity-75" fill="currentColor" d="M4 12a8 8 0 018-8V0C5.373 0 0 5.373 0 12h4zm2 5.291A7.962 7.962 0 014 12H0c0 3.042 1.135 5.824 3 7.938l3-2.647z"></path>
              </svg>
              <div>
                <p className="font-bold">Analisando sites das universidades...</p>
                <p className="text-sm">Este processo pode levar alguns minutos. Por favor, aguarde.</p>
              </div>
            </div>
          </div>
        )}

        {/* Results */}
        {courses.length > 0 && (
          <div className="bg-white rounded-lg shadow-md p-6 mb-8">
            <h2 className="text-2xl font-semibold text-gray-800 mb-6 flex items-center">
              ✅ Cursos Encontrados ({courses.length})
            </h2>
            <div className="grid gap-6">
              {courses.map((course, index) => (
                <div key={index} className="border border-gray-200 rounded-lg p-6 hover:shadow-lg transition-shadow">
                  <div className="flex justify-between items-start mb-4">
                    <div className="flex-1">
                      <h3 className="text-xl font-semibold text-gray-800 mb-2">{course.nome}</h3>
                      <div className="flex flex-wrap gap-2 mb-3">
                        <span className={`px-3 py-1 rounded-full text-sm font-medium ${
                          course.tipo === 'Especialização' 
                            ? 'bg-purple-100 text-purple-800' 
                            : 'bg-green-100 text-green-800'
                        }`}>
                          {course.tipo}
                        </span>
                        <span className="px-3 py-1 bg-blue-100 text-blue-800 rounded-full text-sm font-medium">
                          {course.codigo_universidade}
                        </span>
                      </div>
                    </div>
                  </div>
                  
                  <div className="mb-4">
                    <p className="text-gray-600 mb-2">{course.descricao}</p>
                    <p className="text-sm text-gray-500">
                      <span className="font-medium">Universidade:</span> {course.universidade}
                    </p>
                    {course.prazo_inscricao && (
                      <p className="text-sm text-red-600 font-medium">
                        <span className="font-medium">Prazo:</span> {formatDate(course.prazo_inscricao)}
                      </p>
                    )}
                  </div>

                  <div className="flex flex-wrap gap-3">
                    {course.link_inscricao && (
                      <a
                        href={course.link_inscricao}
                        target="_blank"
                        rel="noopener noreferrer"
                        className="bg-gradient-to-r from-green-500 to-green-600 hover:from-green-600 hover:to-green-700 
                                 text-white font-bold py-2 px-6 rounded-lg transition-all duration-200 
                                 transform hover:scale-105 shadow-md"
                      >
                        📝 Inscrever-se
                      </a>
                    )}
                    <a
                      href={course.url_origem}
                      target="_blank"
                      rel="noopener noreferrer"
                      className="bg-gray-500 hover:bg-gray-600 text-white font-bold py-2 px-6 
                               rounded-lg transition-colors duration-200"
                    >
                      🔗 Ver Site Original
                    </a>
                  </div>
                </div>
              ))}
            </div>
          </div>
        )}

        {/* Search History */}
        {searchHistory.length > 0 && (
          <div className="bg-white rounded-lg shadow-md p-6">
            <h2 className="text-2xl font-semibold text-gray-800 mb-4">📊 Histórico de Buscas</h2>
            <div className="overflow-x-auto">
              <table className="min-w-full table-auto">
                <thead>
                  <tr className="bg-gray-50">
                    <th className="px-4 py-2 text-left">Data</th>
                    <th className="px-4 py-2 text-left">Status</th>
                    <th className="px-4 py-2 text-left">Cursos Encontrados</th>
                  </tr>
                </thead>
                <tbody>
                  {searchHistory.map((search, index) => (
                    <tr key={index} className="border-t">
                      <td className="px-4 py-2">
                        {new Date(search.timestamp).toLocaleString('pt-BR')}
                      </td>
                      <td className="px-4 py-2">
                        <span className={`px-2 py-1 rounded-full text-xs ${
                          search.status === 'completed' 
                            ? 'bg-green-100 text-green-800' 
                            : 'bg-yellow-100 text-yellow-800'
                        }`}>
                          {search.status === 'completed' ? 'Concluída' : 'Processando'}
                        </span>
                      </td>
                      <td className="px-4 py-2">{search.total_courses || 0}</td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          </div>
        )}

        {/* Footer */}
        <div className="text-center mt-12 text-gray-500">
          <p>🎯 Ferramenta desenvolvida para facilitar o acesso aos cursos das universidades públicas cearenses</p>
          <p className="text-sm mt-2">Última atualização: {new Date().toLocaleDateString('pt-BR')}</p>
        </div>
      </div>
    </div>
  );
}

export default App;