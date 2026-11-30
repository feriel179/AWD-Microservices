
package com.awd.candidat.entity;

import jakarta.persistence.*;

import java.util.Set;
import java.util.HashSet;

@Entity
@Table(name = "candidate")
public class Candidate {

    @Id
    @GeneratedValue(strategy = GenerationType.IDENTITY)
    private Long id;

    @Column(nullable = false)
    private String firstname;

    @Column(nullable = false)
    private String lastname;

    @Column(nullable = false, unique = true)
    private String email;

    /**
     * Owning side of the one-to-one relationship:
     * candidate.address_id -> address.id.
     * Saving or deleting a candidate also saves or deletes its address.
     * Unlinking an address keeps the address in the database.
     */
    @OneToOne(cascade = CascadeType.ALL)
    @JoinColumn(
            name = "address_id",
            referencedColumnName = "id",
            unique = true
    )
    private Address address;

    // ==========================================
    // FAVORITE JOBS - OPENFEIGN ATELIER
    // ==========================================

    @ElementCollection
    private Set<Long> favoriteJobs = new HashSet<>();

    // ==========================================
    // CONSTRUCTORS
    // ==========================================

    public Candidate() {
    }

    public Candidate(String firstname, String lastname, String email) {
        this.firstname = firstname;
        this.lastname = lastname;
        this.email = email;
    }

    // ==========================================
    // ADDRESS MANAGEMENT
    // ==========================================

    /**
     * Keeps both sides of the relationship in sync.
     */
    public void setAddress(Address address) {

        if (this.address != null) {
            this.address.setCandidate(null);
        }

        this.address = address;

        if (address != null) {
            address.setCandidate(this);
        }
    }

    // ==========================================
    // GETTERS AND SETTERS
    // ==========================================

    public Long getId() {
        return id;
    }

    public void setId(Long id) {
        this.id = id;
    }

    public String getFirstname() {
        return firstname;
    }

    public void setFirstname(String firstname) {
        this.firstname = firstname;
    }

    public String getLastname() {
        return lastname;
    }

    public void setLastname(String lastname) {
        this.lastname = lastname;
    }

    public String getEmail() {
        return email;
    }

    public void setEmail(String email) {
        this.email = email;
    }

    public Address getAddress() {
        return address;
    }

    // ==========================================
    // FAVORITE JOBS GETTERS AND SETTERS
    // ==========================================

    public Set<Long> getFavoriteJobs() {
        return favoriteJobs;
    }

    public void setFavoriteJobs(Set<Long> favoriteJobs) {
        this.favoriteJobs = favoriteJobs;
    }
}
