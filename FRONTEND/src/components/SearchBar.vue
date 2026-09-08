<template>
  <div class="search-container-wrapper">
    <div class="search-wrapper">
      <!-- Search Input -->
      <div class="search-input-container">
        <input
          v-model="searchQuery"
          type="text"
          class="search-input"
          :placeholder="placeholder"
        />
        <button class="search-button" @click="handleSearch">
          <svg
            xmlns="http://www.w3.org/2000/svg"
            width="20"
            height="20"
            viewBox="0 0 24 24"
            fill="none"
            stroke="currentColor"
            stroke-width="2"
            stroke-linecap="round"
            stroke-linejoin="round"
          >
            <circle cx="11" cy="11" r="8"></circle>
            <path d="m21 21-4.35-4.35"></path>
          </svg>
        </button>
      </div>

      <!-- Status Filter -->
      <div v-if="showStatusFilter" class="filter-container">
        <select v-model="selectedStatus" class="filter-select">
          <option value="">Tous statuts</option>
          <option value="Nouveau">Nouveau</option>
          <option value="A venir">A venir</option>
          <option value="EN_COURS">En cours</option>
          <option value="Fermé">Fermé</option>
        </select>
      </div>

      <!-- Type Filter (Conditional) -->
      <div v-if="filterTypeOptions.length > 0" class="filter-container">
        <select v-model="selectedType" class="filter-select">
          <option value="">Tous types</option>
          <option v-for="option in filterTypeOptions" :key="option.value" :value="option.value">
            {{ option.label }}
          </option>
        </select>
      </div>

      <!-- Category Filter (Conditional) -->
      <div v-if="filterCategoryOptions.length > 0" class="filter-container">
        <select v-model="selectedCategory" class="filter-select">
          <option value="">Toutes catégories</option>
          <option v-for="option in filterCategoryOptions" :key="option.value" :value="option.value">
            {{ option.label }}
          </option>
        </select>
      </div>
    </div>
  </div>
</template>

<script>
export default {
  name: 'SearchBar',
  props: {
    placeholder: {
      type: String,
      default: "Rechercher..."
    },
    initialSearchQuery: {
      type: String,
      default: ''
    },
    initialSelectedStatus: {
      type: String,
      default: ''
    },
    initialSelectedType: {
      type: String,
      default: ''
    },
    initialSelectedCategory: {
      type: String,
      default: ''
    },
    filterTypeOptions: { // New prop for type filter options
      type: Array,
      default: () => []
    },
    filterCategoryOptions: { // New prop for category filter options
      type: Array,
      default: () => []
    },
    showStatusFilter: { // New prop
      type: Boolean,
      default: true
    }
  },
  data() {
    return {
      searchQuery: this.initialSearchQuery,
      selectedStatus: this.initialSelectedStatus,
      selectedType: this.initialSelectedType, // New
      selectedCategory: this.initialSelectedCategory // New
    }
  },
  methods: {
    handleSearch() {
      this.$emit('search', {
        query: this.searchQuery,
        status: this.selectedStatus,
        type: this.selectedType, // New
        category: this.selectedCategory // New
      })
    }
  },
  watch: {
    searchQuery() {
      this.handleSearch()
    },
    selectedStatus() {
      this.handleSearch()
    },
    selectedType() { // New
      this.handleSearch()
    },
    selectedCategory() { // New
      this.handleSearch()
    },
    initialSearchQuery(newVal) {
      this.searchQuery = newVal;
    },
    initialSelectedStatus(newVal) {
      this.selectedStatus = newVal;
    },
    initialSelectedType(newVal) { // New
      this.selectedType = newVal;
    },
    initialSelectedCategory(newVal) { // New
      this.selectedCategory = newVal;
    }
  }
}
</script>

<style scoped>
.search-container-wrapper { /* Renamed from .search-container to avoid conflict and be wrapper */
  width: 100%;
  padding: 20px;
  background-color: white; /* Changed to white */
  border-radius: 12px; /* Added for card style */
  box-shadow: 0 2px 8px rgba(30,60,114,0.1); /* Added for card style */
  margin-bottom: 20px; /* Added for spacing */
}

.search-wrapper {
  display: flex;
  gap: 12px;
  align-items: center;
  max-width: 1400px; /* Keep max-width */
  margin: 0 auto; /* Center content */
}

.search-input-container {
  position: relative;
  flex: 1;
  display: flex;
  align-items: center;
}

.search-input {
  width: 100%;
  padding: 12px 60px 12px 16px;
  font-size: 14px;
  border: 1px solid #d1d5db; /* Light gray border */
  border-radius: 8px; /* Rounded corners */
  outline: none;
  transition: all 0.2s;
  background-color: white; /* White background */
}

.search-input:focus {
  border-color: #2c5282;
  box-shadow: 0 0 0 3px rgba(44, 82, 130, 0.1);
}

.search-input::placeholder {
  color: #9ca3af;
}

.search-button {
  position: absolute;
  right: 0;
  height: 100%;
  padding: 0 20px;
  background-color: #1e3c72; /* Dark blue */
  color: white;
  border: none;
  border-radius: 0 8px 8px 0; /* Rounded corners for button side */
  cursor: pointer;
  transition: background-color 0.2s;
  display: flex;
  align-items: center;
  justify-content: center;
}

.search-button:hover {
  background-color: #2a5298; /* Darker blue on hover */
}

.search-button:active {
  background-color: #1e3c72;
}

.filter-container {
  min-width: 180px;
  /* Ensure same height as search bar */
  height: 44px; /* Approximate height of search input based on padding */
}

.filter-select {
  width: 100%;
  padding: 12px 16px;
  font-size: 14px;
  border: 1px solid #d1d5db;
  border-radius: 8px; /* Rounded corners */
  background-color: white;
  cursor: pointer;
  outline: none;
  transition: all 0.2s;
  appearance: none;
  background-image: url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' width='12' height='12' viewBox='0 0 12 12'%3E%3Cpath fill='%23666' d='M6 9L1 4h10z'/%3E%3C/svg%3E");
  background-repeat: no-repeat;
  background-position: right 12px center;
  padding-right: 36px;
  height: 100%; /* Match height of container */
}

.filter-select:hover {
  border-color: #9ca3af;
}

.filter-select:focus {
  border-color: #2c5282;
  box-shadow: 0 0 0 3px rgba(44, 82, 130, 0.1);
}

/* Responsive Design */
 @media (max-width: 768px) {
  .search-wrapper {
    flex-direction: column;
    align-items: stretch; /* Stretch items to fill width */
  }

  .search-input-container {
    width: 100%;
  }

  .search-button {
    border-radius: 0 8px 8px 0; /* Keep consistent with desktop */
  }

  .filter-container {
    width: 100%;
    min-width: unset;
  }
}
</style>