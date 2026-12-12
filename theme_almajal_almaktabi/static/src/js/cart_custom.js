/** @odoo-module **/

import { rpc } from '@web/core/network/rpc';
import { registry } from '@web/core/registry';
import { Interaction } from '@web/public/interaction';
import wishlistUtils from '@website_sale_wishlist/js/website_sale_wishlist_utils';

export class CartToWishlistAlMajal extends Interaction {
    // هنستهدف صفحة السلة بالكامل عشان ما نتعارضش مع الـ Interactions الافتراضية
    static selector = '.oe_website_sale';

    dynamicContent = {
        // هنراقب كليك زرار "نقل للـ Wishlist" فقط
        '.o_add_to_wishlist': { 't-on-click.prevent': this.moveToWishlist },
    };

    /**
     * نقل المنتج من السلة إلى قائمة الرغبات (Wishlist)
     */
    async moveToWishlist(ev) {
        const button = ev.currentTarget;
        const line = button.closest('.o_cart_product');
        const productId = parseInt(button.dataset.productId || line?.dataset.productId);

        if (!productId || !line) return;

        // 1. إخفاء السطر فوراً لتجربة مستخدم سريعة (Instant Feedback)
        line.style.setProperty('display', 'none', 'important');

        // 2. إضافته للـ Wishlist في قاعدة البيانات (السيرفر)
        await this.waitFor(rpc('/shop/wishlist/add', {
            product_id: productId
        }));

        // 3. تحديث بيانات الـ Wishlist المدمجة في أودو
        wishlistUtils.addWishlistProduct(productId);
        wishlistUtils.updateWishlistNavBar();

        // إجبار أيقونة الهيدر على الظهور لو كانت السلة فارغة (الحل السحري)
        const wishListIds = wishlistUtils.getWishlistProductIds();
        const navWishlistIcons = document.querySelectorAll('.o_wsale_my_wish');

        navWishlistIcons.forEach(icon => {
            icon.style.display = '';
            icon.style.setProperty('display', 'block', 'important');
            icon.classList.remove('d-none');

            const badge = icon.querySelector('.my_wish_quantity');
            if (badge) {
                badge.textContent = wishListIds.length;
                badge.classList.remove('o_animate_blink');
                void badge.offsetWidth;
                badge.classList.add('o_animate_blink');
            }
        });

        // 4. تسليم الراية لكود أودو الـ Standard!
        // هنبحث عن زرار الحذف الافتراضي جوه نفس السطر ونضغط عليه برمجياً
        const standardDeleteBtn = line.querySelector('.js_delete_product');
        if (standardDeleteBtn) {
            standardDeleteBtn.click();
        }
    }
}

// تسجيل التفاعل الجديد بدون ما نمسح التفاعلات الأصلية بتاعت أودو
registry
    .category('public.interactions')
    .add('website_sale.cart_to_wishlist', CartToWishlistAlMajal);