
import { useEffect, useRef, useState } from 'react'
import './App.css'

const API_URL = 'http://192.168.100.13:8000/api'

function App() {
  const [products, setProducts] = useState([])
  const [cart, setCart] = useState([])
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState('')
  const [showCart, setShowCart] = useState(false)
  const [selectedProduct, setSelectedProduct] = useState(null)
  const [orders, setOrders] = useState([])
  const [ordersLoading, setOrdersLoading] = useState(false)
  const [ordersError, setOrdersError] = useState('')
  const [showOrders, setShowOrders] = useState(false)

  const [piUser, setPiUser] = useState(null)
  const [piAccessToken, setPiAccessToken] = useState(null)
  const [piLoginLoading, setPiLoginLoading] = useState(false)
  const piAuthRestored = useRef(false)
  const [piLoginError, setPiLoginError] = useState('')

  const [isAdmin, setIsAdmin] = useState(false)
  const [adminLoading, setAdminLoading] = useState(false)
  const [showAdmin, setShowAdmin] = useState(false)
  const [adminUsers, setAdminUsers] = useState([])
  const [adminUsersLoading, setAdminUsersLoading] = useState(false)
  const [adminUsersError, setAdminUsersError] = useState('')

  useEffect(() => {
    const fetchProducts = async () => {
      try {
        setLoading(true)
        setError('')

        const response = await fetch(`${API_URL}/products/`)

        if (!response.ok) {
          throw new Error(`Erreur API : ${response.status}`)
        }

        const data = await response.json()
        setProducts(data)
      } catch (err) {
        console.error('Erreur de chargement :', err)
        setError('Impossible de charger les produits. Vérifiez que le serveur est démarré.')
      } finally {
        setLoading(false)
      }
    }

    fetchProducts()
  }, [])

  useEffect(() => {
    const fetchCart = async () => {
      try {
        const response = await fetch(`${API_URL}/api/cart/1`)

        if (!response.ok) {
          throw new Error(`Erreur API : ${response.status}`)
        }

        const data = await response.json()
        setCart(data.items)
      } catch (err) {
        console.error('Erreur de chargement du panier :', err)
      }
    }

    fetchCart()
  }, [])


  const addToCart = async (product) => {
    console.log("Produit cliqué :", product)
    console.log("ID du produit :", product.id)

    try {
      const response = await fetch(`${API_URL}/api/cart/1/items`, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({
          product_id: product.id,
          quantity: 1,
        }),
      })

      const data = await response.json()

      if (!response.ok) {
        throw new Error(data.detail || `Erreur API : ${response.status}`)
      }

      setCart(data.items)

    } catch (err) {
      console.error("Erreur d'ajout au panier :", err)
      alert(err.message)
    }
  }


  const updateCartItem = async (itemId, quantity) => {
    try {
      // Si la quantité atteint zéro, supprimer l'article
      const url = quantity === 0
        ? `${API_URL}/api/cart/1/items/${itemId}`
        : `${API_URL}/api/cart/1/items/${itemId}`

      const response = await fetch(url, {
        method: quantity === 0 ? 'DELETE' : 'PATCH',
        headers: {
          'Content-Type': 'application/json',
        },
        ...(quantity > 0 && {
          body: JSON.stringify({ quantity }),
        }),
      })

      const data = await response.json()

      if (!response.ok) {
        throw new Error(data.detail || `Erreur API : ${response.status}`)
      }

      setCart(data.items)

    } catch (err) {
      console.error("Erreur de modification du panier :", err)
      alert(err.message)
    }
  }

  const fetchMyOrders = async () => {
    try {
      setOrdersLoading(true)
      setOrdersError('')
      setShowOrders(true)

      const response = await fetch(`${API_URL}/orders/my-orders`)

      if (!response.ok) {
        throw new Error(`Erreur API : ${response.status}`)
      }

      const data = await response.json()
      setOrders(data)

    } catch (err) {
      console.error('Erreur de chargement des commandes :', err)
      setOrdersError('Impossible de charger vos commandes.')
    } finally {
      setOrdersLoading(false)
    }
  }

  const checkAdminAccess = async (token) => {
    try {
      setAdminLoading(true)

      const response = await fetch(`${API_URL}/admin/access-check`, {
        headers: {
          Authorization: `Bearer ${token}`,
        },
      })

      setIsAdmin(response.ok)
    } catch (err) {
      console.error('Erreur de vérification administrateur :', err)
      setIsAdmin(false)
    } finally {
      setAdminLoading(false)
    }
  }

  const fetchAdminUsers = async () => {
    try {
      setAdminUsersLoading(true)
      setAdminUsersError('')

      const response = await fetch(`${API_URL}/admin/users`, {
        headers: {
          Authorization: `Bearer ${piAccessToken}`,
        },
      })

      if (!response.ok) {
        throw new Error('Impossible de récupérer les utilisateurs.')
      }

      const data = await response.json()
      setAdminUsers(data)

    } catch (err) {
      setAdminUsersError(err.message)
    } finally {
      setAdminUsersLoading(false)
    }
  }

  const updateUserStatus = async (userId, isActive) => {
  try {
    const response = await fetch(`${API_URL}/admin/users/${userId}/status`, {
      method: 'PATCH',
      headers: {
        'Content-Type': 'application/json',
        Authorization: `Bearer ${piAccessToken}`,
      },
      body: JSON.stringify({ is_active: isActive }),
    })

    const data = await response.json()

    if (!response.ok) {
      throw new Error(data.detail || 'Erreur lors de la modification')
    }

    setAdminUsers((currentUsers) =>
      currentUsers.map((user) =>
        user.id === userId ? { ...user, is_active: data.is_active } : user
      )
    )
  } catch (error) {
    setAdminUsersError(error.message)
  }
}
  const handlePiLogin = async () => {
    try {
      setPiLoginLoading(true)
      setPiLoginError('')

      if (!window.Pi) {
        throw new Error('Le SDK Pi est indisponible.')
      }

      const auth = await window.Pi.authenticate(
        ['username'],
        (payment) => {
          console.warn(
            'Paiement Pi incomplet détecté :',
            payment.identifier
          )
        }
      )

      const response = await fetch(`${API_URL}/auth/verify`, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({
          accessToken: auth.accessToken,
        }),
      })

      const verifiedUser = await response.json()

      if (!response.ok) {
        throw new Error(
          verifiedUser.detail || 'Échec de la vérification Pi.'
        )
      }

      if (!verifiedUser.authenticated) {
        throw new Error('Identité Pi non confirmée par TechShop.')
      }

      setPiUser(auth.user)
      setPiAccessToken(auth.accessToken)
      await checkAdminAccess(auth.accessToken)

      console.log('Utilisateur vérifié par le backend :', verifiedUser)

      console.log('Connexion Pi réussie :', auth.user.username)

    } catch (err) {
      console.error('Erreur de connexion Pi :', err)
      setPiLoginError(err.message || 'Échec de la connexion Pi.')
    } finally {
      setPiLoginLoading(false)
    }
  }
  useEffect(() => {
    if (piAuthRestored.current) return
    piAuthRestored.current = true

    const restorePiSession = async () => {
      try {
        if (!window.Pi) return

        const auth = await window.Pi.authenticate(
          ['username'],
          (payment) => {
            console.warn(
              'Paiement Pi incomplet détecté :',
              payment.identifier
            )
          }
        )

        const response = await fetch(`${API_URL}/auth/verify`, {
          method: 'POST',
          headers: {
            'Content-Type': 'application/json',
          },
          body: JSON.stringify({
            accessToken: auth.accessToken,
          }),
        })

        const verifiedUser = await response.json()

        if (!response.ok || !verifiedUser.authenticated) {
          throw new Error('Session Pi non vérifiée.')
        }

        setPiUser(auth.user)
        setPiAccessToken(auth.accessToken)
        await checkAdminAccess(auth.accessToken)

        console.log('Session Pi restaurée :', auth.user.username)
      } catch (err) {
        console.warn('Restauration de session Pi impossible :', err)
      }
    }

    restorePiSession()
  }, [])
  return (
    <div className="app">
      <header className="navbar">
        <a href="#" className="brand">
          <span className="brand-icon">T</span>
          <span>TechShop<span className="brand-pi"> π</span></span>
        </a>

        <nav>
          <a href="#home">Welcome</a>
          <a href="#products">Store</a>
          <a href="#about">About</a>
          <a
            href="#orders"
            onClick={(e) => {
              e.preventDefault()
              fetchMyOrders()
            }}
          >
            My Orders
          </a>
          {isAdmin && (
            <a
              href="#admin"
              onClick={(e) => {
                e.preventDefault()
                setShowAdmin(true)
              }}
            >
              Admin
            </a>
          )}
        </nav>

        <div className="nav-actions">
          <button className="cart-button"
            onClick={() => setShowCart(true)}
          >
            🛒 <span>Cart ({cart.reduce((total, item) => total + item.quantity, 0)})</span>
          </button>
          <button
            className="login-button"
            onClick={handlePiLogin}
            disabled={piLoginLoading}
          >
            {piLoginLoading
              ? 'Connexion...'
              : piUser
                ? `π ${piUser.username}`
                : 'π Connexion'}
          </button>
        </div>
        {piLoginError && (
          <p role="alert">{piLoginError}</p>
        )}
      </header>

      <main>
        {showAdmin ? (
          <section className="admin-panel">
            <div className="admin-header">
              <h2>Administration</h2>
            <button
              className="admin-close-button"
              onClick={() => setShowAdmin(false)}
              aria-label="Fermer l'administration"
            >
              ✕
            </button>
            </div>

            <button
              className="admin-action-button"
              onClick={fetchAdminUsers}
              disabled={adminUsersLoading}
            >
              {adminUsersLoading ? 'Chargement...' : 'Charger les utilisateurs'}
            </button>

            {adminUsersError && (
              <p role="alert">{adminUsersError}</p>
            )}

            <div className="admin-users">
              {[...adminUsers]
                .sort((a, b) => Number(b.is_admin) - Number(a.is_admin))
                .map((user) => (
                  <div className="admin-user" key={user.id}>
                    <strong>{user.username || `Utilisateur #${user.id}`}</strong>
                    <span>{user.is_admin ? 'Administrateur' : 'Utilisateur'}</span>
                    <span>{user.is_active ? 'Actif' : 'Désactivé'}</span>
                    <button
                      className="admin-action-button"
                      onClick={() => updateUserStatus(user.id, !user.is_active)}
                    >
                    {user.is_active ? 'Désactiver' : 'Activer'}
                    </button>
                  </div>
                ))}
            </div>
          </section>
        ) : (
          <>
            {!showOrders && (
              <>
                <section className="hero-section" id="home">
                  <div className="hero-content">
                    <span className="eyebrow">✦ TECHNOLOGIE & INNOVATION</span>

                    <h1>
                      Technology
                      <br />
                      <span>at your fingertips.</span>
                    </h1>

                    <p>
                      Discover the new shopping experience.
                      Select your favorite tech products
                      and pay simply with Pi Network.
                    </p>

                    <a href="#products" className="primary-button">
                      Explore the store <span>→</span>
                    </a>

                    <div className="hero-stats">
                      <div>
                        <strong>Pi</strong>
                        <span>Paiement en Pi</span>
                      </div>
                      <div>
                        <strong>100%</strong>
                        <span>Digital Experience</span>
                      </div>
                      <div>
                        <strong>24/7</strong>
                        <span>Online Store</span>
                      </div>
                    </div>
                  </div>

                  <div className="hero-visual">
                    <div className="glow"></div>
                    <div className="floating-tag">✦ Powered by Pi Network</div>
                    <div className="pi-image-container">
                      <img
                        src="/images/pi-network.jpg"
                        alt="Pi Network"
                        className="pi-network-image"
                      />
                    </div>

                  </div>
                </section>

                <section className="products-section" id="products">
                  <div className="section-heading">
                    <div>
                      <span className="eyebrow">OUR SELECTION</span>
                      <h2>Our Products</h2>
                      <p>Discover our technological catalog.</p>
                    </div>
                    <span className="product-count">
                      {products.length} product(s)
                    </span>
                  </div>

                  <div className="product-grid">
                    {loading ? (
                      <p>Loading products...</p>
                    ) : error ? (
                      <p role="alert">{error}</p>
                    ) : products.length === 0 ? (
                      <p>No products available at the moment.</p>
                    ) : (
                      products.map((product) => (

                        <article className="product-card" key={product.id}>
                          <div className="product-image">
                            <span className="product-badge">
                              {product.stock_quantity > 0 ? 'Available' : 'Out of Stock'}
                            </span>

                            {product.image_url && (
                              <img src={product.image_url} alt={product.name} />
                            )}
                          </div>

                          <div className="product-info">
                            <span className="product-category">Technologie</span>
                            <h3>{product.name}</h3>
                            <p>{product.description}</p>

                            <div className="product-bottom">
                              <div className="price">
                                <strong>{product.price_pi}</strong>
                                <span>π</span>
                              </div>

                              <div className="product-actions">
                                <button
                                  className="add-button"
                                  onClick={() => addToCart(product)}
                                  disabled={product.stock_quantity <= 0}
                                >
                                  + Add to Cart
                                </button>

                                <button
                                  className="details-button"
                                  onClick={() => setSelectedProduct(product)}
                                >
                                  Details
                                </button>
                              </div>
                            </div>
                          </div>
                        </article>

                      ))
                    )}
                  </div>
                </section>

                <section className="about-section" id="about">
                  <span className="eyebrow">OUR ENGAGEMENT</span>
                  <h2>A new way to shop.</h2>
                  <p>
                    TechShop Pi Edition combines e-commerce
                    and the Pi Network ecosystem to offer a simple and modern
                    shopping experience.
                  </p>
                </section>
              </>
            )
            }

            {
              showOrders && (
                <section className="orders-section" id="orders">
                  <div className="section-heading">
                    <div>
                      <span className="eyebrow">CUSTOMER ACCOUNT</span>
                      <h2>My Orders</h2>
                      <p>Track your purchases on TechShop Pi Edition.</p>
                    </div>

                    <button
                      className="details-button"
                      onClick={() => setShowOrders(false)}
                    >
                      ← Back to Store
                    </button>
                  </div>

                  {ordersLoading ? (
                    <p>Loading your orders...</p>
                  ) : ordersError ? (
                    <p role="alert">{ordersError}</p>
                  ) : orders.length === 0 ? (
                    <p>You haven't placed any orders yet.</p>
                  ) : (
                    <div className="orders-list">
                      {orders.map((order) => (
                        <article className="order-card" key={order.id}>
                          <div className="order-header">
                            <div>
                              <h3>{order.order_number}</h3>
                              <span>
                                {new Date(order.created_at).toLocaleDateString()}
                              </span>
                            </div>

                            <span className={`order-status ${order.status}`}>
                              {order.status.replaceAll('_', ' ')}
                            </span>
                          </div>

                          <div className="order-items">
                            {order.items.map((item) => (
                              <div className="order-item" key={item.id}>
                                <span>{item.product_name} × {item.quantity}</span>
                                <strong>{Number(item.subtotal_pi).toFixed(2)} π</strong>
                              </div>
                            ))}
                          </div>

                          <div className="order-total">
                            <span>Total</span>
                            <strong>{Number(order.total_pi).toFixed(2)} π</strong>
                          </div>

                          <p className="order-delivery">
                            Delivery: {order.shipping_city}, {order.shipping_country}
                          </p>
                        </article>
                      ))}
                    </div>
                  )}
                </section>
              )
            }

            {
              showCart && (
                <div className="cart-overlay" onClick={() => setShowCart(false)}>
                  <div className="cart-drawer" onClick={(e) => e.stopPropagation()}>

                    <div className="cart-header">
                      <h2>Shopping Cart</h2>
                      <button onClick={() => setShowCart(false)}>✕</button>
                    </div>

                    {cart.length === 0 ? (
                      <p className="empty-cart">Your cart is empty.</p>
                    ) : (
                      <>
                        <div className="cart-items">
                          {cart.map((item) => (
                            <div className="cart-item" key={item.id}>

                              <img src={item.image_url} alt={item.name} />

                              <div className="cart-item-info">
                                <h3>{item.name}</h3>
                                <p>{item.price_pi} π</p>


                                <div className="quantity-controls">
                                  <button
                                    onClick={() => updateCartItem(item.id, item.quantity - 1)}
                                  >
                                    −
                                  </button>

                                  <span>{item.quantity}</span>

                                  <button
                                    onClick={() => updateCartItem(item.id, item.quantity + 1)}
                                  >
                                    +
                                  </button>
                                </div>

                              </div>

                              <strong>{(Number(item.price_pi) * item.quantity).toFixed(2)} π</strong>

                            </div>
                          ))}
                        </div>

                        <div className="cart-footer">
                          <div className="cart-total">
                            <span>Total</span>
                            <strong>
                              {cart.reduce(
                                (total, item) =>
                                  total + Number(item.price_pi) * item.quantity,
                                0
                              ).toFixed(2)} π
                            </strong>
                          </div>

                          <button className="checkout-button">
                            Proceed to Checkout
                          </button>
                        </div>
                      </>
                    )}

                  </div>
                </div>
              )
            }

          </>
        )}
      </main >

      <footer>
        <a href="#home" className="brand">
          <span className="brand-icon">T</span>
          <span>TechShop<span className="brand-pi"> π</span></span>
        </a>
        <p>© 2026 TechShop Pi Edition. All rights reserved.</p>
        <span>Powered by Pi Network π</span>
      </footer>

      {
        selectedProduct && (
          <div
            className="details-overlay"
            onClick={() => setSelectedProduct(null)}
          >
            <div
              className="details-modal"
              onClick={(e) => e.stopPropagation()}
            >
              <button
                className="details-close"
                onClick={() => setSelectedProduct(null)}
              >
                ×
              </button>

              {selectedProduct.image_url && (
                <img
                  src={selectedProduct.image_url}
                  alt={selectedProduct.name}
                />
              )}

              <h2>{selectedProduct.name}</h2>

              <p>{selectedProduct.description}</p>

              <div className="details-price">
                {selectedProduct.price_pi} π
              </div>

              <span>
                {selectedProduct.stock_quantity > 0
                  ? 'Available'
                  : 'Out of Stock'}
              </span>
            </div>
          </div>
        )
      }

    </div >

  )
}

export default App
